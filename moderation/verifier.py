"""
Advanced Epistemic Claim Verification Engine
Stable, research-grade claim verification pipeline.
"""

import concurrent.futures
import numpy as np
import re

from ddgs import DDGS
from sentence_transformers import SentenceTransformer, util
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import nltk

from moderation.scraper import scrape
from moderation.credibility import credibility_score

from config.settings import (
    MAX_VERIFICATION_SOURCES,
    TOP_QUOTES_PER_SOURCE,
    ENTAILMENT_THRESHOLD,
    CONTRADICTION_THRESHOLD,
    VERDICT_CONFIDENCE_RATIO
)

from nltk.tokenize import sent_tokenize

###############################################################
# DEVICE SELECTION
###############################################################

if torch.backends.mps.is_available():
    DEVICE = "mps"
elif torch.cuda.is_available():
    DEVICE = "cuda"
else:
    DEVICE = "cpu"

# Globals for lazy loading
_embedder = None
_tokenizer = None
_nli_model = None

def get_models():
    """Lazy load models only when needed."""
    global _embedder, _tokenizer, _nli_model
    
    if _embedder is None:
        print("📥 Loading SentenceTransformer...")
        _embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    
    if _tokenizer is None:
        print("📥 Loading BART Tokenizer...")
        _tokenizer = AutoTokenizer.from_pretrained("facebook/bart-large-mnli")
        
    if _nli_model is None:
        print("📥 Loading BART NLI Model...")
        _nli_model = AutoModelForSequenceClassification.from_pretrained(
            "facebook/bart-large-mnli"
        ).to(DEVICE)
        _nli_model.eval()
        
    return _embedder, _tokenizer, _nli_model

###############################################################
# CACHE
###############################################################

NLI_CACHE = {}

###############################################################
# CLAIM → SEARCH QUERY COMPRESSION
###############################################################

def compress_query(claim):
    cleaned = re.sub(r"[^a-zA-Z0-9\s]", "", claim)
    words = cleaned.split()
    if len(words) <= 12:
        return " ".join(words)

    keywords = [
        word for word in words
        if len(word) > 3 and word.lower() not in {
            "that", "with", "from", "this", "which", "their", "there",
            "about", "because", "those", "these", "would", "could"
        }
    ]
    return " ".join((words[:8] + keywords[8:12])[:12])

###############################################################
# WEB SEARCH
###############################################################

def web_search(query):

    urls = []

    try:
        with DDGS() as ddgs:

            results = ddgs.text(
                query,
                max_results=MAX_VERIFICATION_SOURCES
            )

            for r in results:
                urls.append(r["href"])

    except Exception as e:
        print("Search error:", e)

    return urls

###############################################################
# FACTUAL SENTENCE FILTER
###############################################################

def factual_filter(sentence):

    if len(sentence) < 40:
        return False

    low_signal = [
        "i believe",
        "opinion",
        "editorial",
        "arguably",
        "perhaps"
    ]

    s = sentence.lower()

    if any(x in s for x in low_signal):
        return False

    return True

###############################################################
# EXTRACT BEST QUOTES
###############################################################

def best_quotes(claim, text):

    sentences = sent_tokenize(text)

    sentences = [s for s in sentences if factual_filter(s)]

    if not sentences:
        return []

    embedder, _, _ = get_models()
    embeddings = embedder.encode(
        [claim] + sentences,
        convert_to_tensor=True
    )

    similarities = util.cos_sim(
        embeddings[0],
        embeddings[1:]
    )[0].cpu().numpy()

    ranked = np.argsort(-similarities)

    return [
        sentences[i]
        for i in ranked[:TOP_QUOTES_PER_SOURCE]
    ]


def parse_context_evidence(evidence_context):
    """
    Parse structured evidence block lines into (source, text) items.
    """

    if not evidence_context:
        return []

    items = []
    for raw_line in evidence_context.splitlines():
        line = raw_line.strip()
        if not line or not line.startswith("["):
            continue
        parts = [part.strip() for part in line.split("|") if part.strip()]
        source = parts[0]
        text = " ".join(parts[1:]) if len(parts) > 1 else line
        items.append((source, text))
    return items


def verify_against_context(claim, evidence_context):
    """
    Check the claim against the same evidence block the agent used.
    """

    candidates = parse_context_evidence(evidence_context)
    if not candidates:
        return None

    best_entail = 0.0
    best_contra = 0.0
    best_item = None

    for source, text in candidates:
        entailment, contradiction = nli_check(claim, text)
        if entailment > best_entail:
            best_entail = entailment
            best_item = (source, text, entailment, contradiction, "context")
        if contradiction > best_contra:
            best_contra = contradiction

    if best_item is None:
        return None

    confidence = round(abs(best_entail - best_contra) / max(best_entail + best_contra, 1e-6), 2)
    evidence = [best_item]

    if best_entail >= ENTAILMENT_THRESHOLD and best_entail > best_contra:
        return "SUPPORTED", evidence, confidence, "context"

    if best_entail >= 0.45 and best_contra < CONTRADICTION_THRESHOLD:
        return "OVERSTATED", evidence, confidence, "context"

    return None

###############################################################
# NLI CHECK
###############################################################

def nli_check(claim, sentence):

    key = claim + sentence

    if key in NLI_CACHE:
        return NLI_CACHE[key]

    _, tokenizer, nli_model = get_models()
    inputs = tokenizer(
        sentence,
        claim,
        return_tensors="pt",
        truncation=True,
        max_length=512
    ).to(DEVICE)

    with torch.no_grad():
        logits = nli_model(**inputs).logits

    probs = torch.softmax(logits, dim=1)[0]

    contradiction, neutral, entailment = probs.tolist()

    result = (entailment, contradiction)

    NLI_CACHE[key] = result

    return result

###############################################################
# VERIFY SINGLE CLAIM
###############################################################

def verify_claim(claim, evidence_context=None):
    """
    Evidence-first verification:
    1. Check the claim against the agent's provided evidence block
    2. Fall back to external web verification
    """

    context_result = verify_against_context(claim, evidence_context)
    if context_result:
        verdict, evidence, confidence, provenance = context_result
        return verdict, evidence, confidence, provenance

    query = compress_query(claim)
    urls = web_search(query)

    support_evidence = []
    contradiction_evidence = []

    ###########################################################
    # PARALLEL SCRAPING
    ###########################################################

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        texts = list(executor.map(scrape, urls))

    ###########################################################
    # PROCESS SOURCES
    ###########################################################

    for url, text in zip(urls, texts):

        weight = credibility_score(url)

        if weight == 0 or not text:
            continue

        quotes = best_quotes(claim, text)

        for q in quotes:

            entailment, contradiction = nli_check(claim, q)

            weighted_entail = entailment * weight
            weighted_contra = contradiction * weight
            entry = (url, q, entailment, contradiction, "external")
            support_evidence.append((weighted_entail, entry))
            contradiction_evidence.append((weighted_contra, entry))

    ###########################################################
    # VERDICT
    ###########################################################

    support_evidence.sort(key=lambda item: item[0], reverse=True)
    contradiction_evidence.sort(key=lambda item: item[0], reverse=True)

    top_support = support_evidence[:3]
    top_contra = contradiction_evidence[:3]

    best_entail = top_support[0][0] if top_support else 0.0
    best_contra = top_contra[0][0] if top_contra else 0.0
    avg_entail = sum(score for score, _ in top_support) / len(top_support) if top_support else 0.0
    avg_contra = sum(score for score, _ in top_contra) / len(top_contra) if top_contra else 0.0
    total = avg_entail + avg_contra

    if total == 0:
        return "UNVERIFIABLE", [], 0.0, "external"

    confidence = round(abs(avg_entail - avg_contra) / total, 2)
    evidence = [entry for _, entry in top_support[:2]] + [entry for _, entry in top_contra[:1]]

    if avg_entail >= ENTAILMENT_THRESHOLD and avg_entail > avg_contra * VERDICT_CONFIDENCE_RATIO:
        return "SUPPORTED", evidence[:3], confidence, "external"

    if avg_contra >= CONTRADICTION_THRESHOLD and avg_contra > avg_entail * (VERDICT_CONFIDENCE_RATIO + 0.15):
        return "CONTRADICTED", evidence[:3], confidence, "external"

    if avg_entail >= 0.45 and avg_contra < CONTRADICTION_THRESHOLD:
        return "OVERSTATED", evidence[:3], confidence, "external"

    if best_entail > 0.3 or best_contra > 0.3:
        return "MIXED", evidence[:3], confidence, "external"

    return "UNVERIFIABLE", evidence[:3], confidence, "external"
