"""
Metrics Engine — Quantitative Evaluation of Debate Quality

Pure-function analyzers that consume a structured debate log (JSON)
and produce numerical metrics across 6 dimensions:

    1. Factual Reliability
    2. Reasoning Quality
    3. Debate Evolution
    4. Governance Impact
    5. Multi-Agent Dynamics
    6. System Comparison Summary

All functions take a debate log dict (from DebateLogger) and return
metric dicts. No LLM calls. Fully deterministic and reproducible.
"""

import re
import math


###############################################################
# §1 — FACTUAL RELIABILITY METRICS
###############################################################

def compute_factual_metrics(debate_log, granularity="debate"):
    """
    Compute factual reliability metrics.

    Args:
        debate_log:   Full debate log dict
        granularity:  'debate' | 'round' | 'side' | 'speech'

    Returns:
        Dict of factual reliability metrics
    """

    moderation_events = debate_log.get("moderation_events", [])

    if granularity == "debate":
        return _factual_aggregate(moderation_events)

    elif granularity == "round":
        rounds = {}
        for event in moderation_events:
            r = event["round"]
            if r not in rounds:
                rounds[r] = []
            rounds[r].append(event)
        return {f"round_{r}": _factual_aggregate(evts) for r, evts in sorted(rounds.items())}

    elif granularity == "side":
        sides = {}
        for event in moderation_events:
            s = event["side"]
            if s not in sides:
                sides[s] = []
            sides[s].append(event)
        return {s: _factual_aggregate(evts) for s, evts in sides.items()}

    elif granularity == "speech":
        return [_factual_from_single_event(e) for e in moderation_events]

    return _factual_aggregate(moderation_events)


def _factual_aggregate(events):
    """Aggregate factual metrics across a list of moderation events."""

    total = 0
    supported = 0
    contradicted = 0
    overstated = 0
    mixed = 0
    unverifiable = 0

    for event in events:
        total += event.get("claims_checked", 0)
        supported += event.get("supported", 0)
        contradicted += event.get("contradicted", 0)
        overstated += event.get("overstated", 0)
        mixed += event.get("mixed", 0)
        unverifiable += event.get("unverifiable", 0)

    return {
        "claims_total": total,
        "claims_supported": supported,
        "claims_contradicted": contradicted,
        "claims_overstated": overstated,
        "claims_mixed": mixed,
        "claims_unverifiable": unverifiable,
        "hallucination_rate": _safe_div(contradicted + overstated, total),
        "factual_accuracy": _safe_div(supported, supported + contradicted + overstated),
        "unverifiable_proportion": _safe_div(unverifiable, total),
    }


def _factual_from_single_event(event):
    """Extract factual metrics from a single moderation event."""

    total = event.get("claims_checked", 0)
    supported = event.get("supported", 0)
    contradicted = event.get("contradicted", 0)
    overstated = event.get("overstated", 0)
    unverifiable = event.get("unverifiable", 0)

    return {
        "agent": event.get("agent"),
        "round": event.get("round"),
        "turn": event.get("turn"),
        "claims_total": total,
        "claims_supported": supported,
        "claims_contradicted": contradicted,
        "claims_overstated": overstated,
        "hallucination_rate": _safe_div(contradicted + overstated, total),
        "factual_accuracy": _safe_div(supported, supported + contradicted + overstated),
    }


###############################################################
# §2 — REASONING QUALITY METRICS
###############################################################

def compute_reasoning_metrics(debate_log):
    """
    Compute reasoning quality indicators from speeches and judge data.

    Returns:
        Dict with reasoning quality metrics
    """

    speeches = debate_log.get("speeches", [])
    judge = debate_log.get("judge", {}) or {}

    if not speeches:
        return _empty_reasoning()

    # Word counts
    word_counts = [s.get("word_count", 0) for s in speeches]
    avg_words = sum(word_counts) / len(word_counts) if word_counts else 0

    # Citation density
    citation_counts = []
    for s in speeches:
        text = s.get("text", "")
        citations = len(re.findall(r"\[(?:WEB|WIKI|PAPER)-\d+\]", text, re.IGNORECASE))
        citation_counts.append(citations)

    total_citations = sum(citation_counts)
    total_words = sum(word_counts)
    citation_density = _safe_div(total_citations, total_words) * 100  # per 100 words

    # Evidence grounding ratio
    speeches_with_citations = sum(1 for c in citation_counts if c > 0)
    evidence_grounding_ratio = _safe_div(speeches_with_citations, len(speeches))

    # Rebuttal rate (proxy: speeches mentioning "previous speaker" or "opponent")
    rebuttal_keywords = ["previous speaker", "opponent", "the opposition",
                         "contrary to", "however", "rebut", "counter"]
    speeches_with_rebuttals = 0
    for s in speeches:
        text = s.get("text", "").lower()
        if any(kw in text for kw in rebuttal_keywords):
            speeches_with_rebuttals += 1

    rebuttal_rate = _safe_div(speeches_with_rebuttals, len(speeches))

    # Parse Judge Scorecard scores if available
    judge_scores = parse_judge_scorecard(judge.get("scorecard", ""))

    return {
        "avg_speech_length": round(avg_words, 1),
        "total_citations": total_citations,
        "citation_density_per_100w": round(citation_density, 3),
        "evidence_grounding_ratio": round(evidence_grounding_ratio, 3),
        "rebuttal_rate": round(rebuttal_rate, 3),
        "speeches_count": len(speeches),
        "judge_scores": judge_scores,
    }


def parse_judge_scorecard(scorecard_text):
    """
    Extract numerical 1-10 scores from the Judge scorecard text via regex.
    Robust against case variation and slight semantic differences.
    """
    if not scorecard_text:
        return {}

    scores = {"aff": {}, "neg": {}}

    mapping = {
        "logical coherence": "coherence",
        "evidence quality": "evidence",
        "rebuttal effectiveness": "rebuttal",
        "argument diversity": "diversity",
        "persuasive impact": "persuasiveness",
        "reb integration effectiveness": "rebuttal"
    }

    current_side = None
    for raw_line in scorecard_text.splitlines():
        line = " ".join(raw_line.split())
        upper = line.upper()
        if upper.startswith("AFFIRMATIVE"):
            current_side = "aff"
            continue
        if upper.startswith("NEGATIVE"):
            current_side = "neg"
            continue
        if not current_side:
            continue

        lower_line = line.lower()
        for label, key in mapping.items():
            if label in lower_line:
                match = re.search(r"(\d+)\s*/\s*10", line)
                if not match:
                    match = re.search(r":\s*(\d+)\b", line)
                if match:
                    scores[current_side][key] = int(match.group(1))

    return scores


def _empty_reasoning():
    return {
        "avg_speech_length": 0,
        "total_citations": 0,
        "citation_density_per_100w": 0,
        "evidence_grounding_ratio": 0,
        "rebuttal_rate": 0,
        "speeches_count": 0,
    }


###############################################################
# §3 — DEBATE EVOLUTION METRICS
###############################################################

def compute_evolution_metrics(debate_log):
    """
    Compute round-over-round evolution of key metrics.

    Returns:
        Dict with trajectory arrays and convergence indicators
    """

    moderation_events = debate_log.get("moderation_events", [])
    speeches = debate_log.get("speeches", [])

    if not moderation_events and not speeches:
        return {"trajectories": {}, "convergence": {}}

    # Group moderation events by round
    rounds_mod = {}
    for event in moderation_events:
        r = event["round"]
        if r not in rounds_mod:
            rounds_mod[r] = []
        rounds_mod[r].append(event)

    # Group speeches by round
    rounds_speech = {}
    for s in speeches:
        r = s["round"]
        if r not in rounds_speech:
            rounds_speech[r] = []
        rounds_speech[r].append(s)

    # Factual accuracy trajectory
    accuracy_trajectory = []
    hallucination_trajectory = []

    for r in sorted(rounds_mod.keys()):
        metrics = _factual_aggregate(rounds_mod[r])
        accuracy_trajectory.append(metrics["factual_accuracy"])
        hallucination_trajectory.append(metrics["hallucination_rate"])

    # Proxy trajectories (Reasoning/Dynamics)
    citation_trajectory = []
    rebuttal_trajectory = []
    word_count_trajectory = []

    rebuttal_keywords = ["previous speaker", "opponent", "the opposition",
                         "contrary to", "however", "rebut", "counter"]

    for r in sorted(rounds_speech.keys()):
        total_citations = 0
        total_words = 0
        rebuttals = 0
        for s in rounds_speech[r]:
            text = s.get("text", "")
            total_citations += len(re.findall(r"\[(?:WEB|WIKI|PAPER)-\d+\]", text, re.IGNORECASE))
            total_words += s.get("word_count", 0)
            if any(kw in text.lower() for kw in rebuttal_keywords):
                rebuttals += 1
        
        citation_trajectory.append(round(_safe_div(total_citations, total_words) * 100, 3))
        rebuttal_trajectory.append(round(_safe_div(rebuttals, len(rounds_speech[r])), 3))
        word_count_trajectory.append(round(_safe_div(total_words, len(rounds_speech[r])), 1))

    # Convergence: delta between first and last round
    convergence = {}
    if len(accuracy_trajectory) >= 2:
        convergence["factual_accuracy_delta"] = round(
            accuracy_trajectory[-1] - accuracy_trajectory[0], 4
        )
    if len(rebuttal_trajectory) >= 2:
        convergence["rebuttal_rate_delta"] = round(
            rebuttal_trajectory[-1] - rebuttal_trajectory[0], 4
        )

    return {
        "trajectories": {
            "factual_accuracy": accuracy_trajectory,
            "hallucination_rate": hallucination_trajectory,
            "citation_density": citation_trajectory,
            "rebuttal_rate": rebuttal_trajectory,
            "avg_word_count": word_count_trajectory,
        },
        "convergence": convergence,
    }


###############################################################
# §4 — GOVERNANCE IMPACT METRICS
###############################################################

def compute_governance_metrics(debate_log):
    """
    Compute metrics quantifying the moderator's impact.

    Returns:
        Dict with governance impact indicators
    """

    moderation_events = debate_log.get("moderation_events", [])
    metadata = debate_log.get("metadata", {})

    enable_moderator = metadata.get("enable_moderator", False)

    if not enable_moderator or not moderation_events:
        return {
            "moderator_active": False,
            "regeneration_count": 0,
            "regeneration_rate": 0,
            "total_claims_checked": 0,
            "total_contradicted": 0,
            "epistemic_correction_delta": 0,
            "hallucination_memory_size": 0,
        }

    total_speeches = len(debate_log.get("speeches", []))
    regeneration_count = sum(
        1 for e in moderation_events if e.get("regeneration_triggered", False)
    )
    total_claims = sum(e.get("claims_checked", 0) for e in moderation_events)
    total_contradicted = sum(e.get("contradicted", 0) for e in moderation_events)
    total_overstated = sum(e.get("overstated", 0) for e in moderation_events)
    contradiction_reduction_values = []

    for speech in debate_log.get("speeches", []):
        initial = speech.get("initial_contradicted", 0)
        final = speech.get("final_contradicted", initial)
        if initial > 0:
            contradiction_reduction_values.append(_safe_div(initial - final, initial))

    return {
        "moderator_active": True,
        "regeneration_count": regeneration_count,
        "regeneration_rate": round(_safe_div(regeneration_count, total_speeches), 3),
        "total_claims_checked": total_claims,
        "total_contradicted": total_contradicted,
        "total_overstated": total_overstated,
        "epistemic_correction_delta": round(
            _safe_div(regeneration_count, total_contradicted + total_overstated), 3
        ) if (total_contradicted + total_overstated) > 0 else 0,
        "hallucination_memory_size": total_contradicted + total_overstated,
        "contradiction_reduction_after_regen": round(
            sum(contradiction_reduction_values) / len(contradiction_reduction_values), 4
        ) if contradiction_reduction_values else 0.0,
    }


###############################################################
# §5 — MULTI-AGENT DYNAMICS METRICS
###############################################################

def compute_dynamics_metrics(debate_log):
    """
    Compute multi-agent interaction metrics.

    Note: Semantic similarity requires sentence-transformers.
    This function computes text-level proxies that don't need models.
    For full semantic analysis, use compute_semantic_dynamics().

    Returns:
        Dict with dynamics indicators
    """

    speeches = debate_log.get("speeches", [])

    if not speeches:
        return _empty_dynamics()

    # Unique argument estimation via sentence-level deduplication
    all_sentences = []
    per_agent_sentences = {}

    for s in speeches:
        text = s.get("text", "")
        agent = s.get("agent", "")
        sentences = [sent.strip() for sent in text.split(".") if len(sent.strip()) > 20]
        all_sentences.extend(sentences)

        if agent not in per_agent_sentences:
            per_agent_sentences[agent] = []
        per_agent_sentences[agent].extend(sentences)

    # Vocabulary richness (type-token ratio)
    all_words = " ".join(s.get("text", "") for s in speeches).lower().split()
    type_token_ratio = _safe_div(len(set(all_words)), len(all_words))

    # Per-side sentence counts
    aff_sentences = sum(
        len(per_agent_sentences.get(a, []))
        for a in per_agent_sentences if a.startswith("AFF")
    )
    neg_sentences = sum(
        len(per_agent_sentences.get(a, []))
        for a in per_agent_sentences if a.startswith("NEG")
    )

    return {
        "total_agents": len(per_agent_sentences),
        "total_sentences": len(all_sentences),
        "aff_sentences": aff_sentences,
        "neg_sentences": neg_sentences,
        "type_token_ratio": round(type_token_ratio, 4),
        "avg_sentences_per_agent": round(
            _safe_div(len(all_sentences), len(per_agent_sentences)), 1
        ),
    }


def compute_semantic_dynamics(debate_log):
    """
    Compute semantic similarity metrics using sentence-transformers.
    Requires the embedder model (already loaded in verifier.py).

    Returns:
        Dict with semantic diversity metrics
    """

    try:
        from moderation.verifier import embedder
        from sentence_transformers import util
    except ImportError:
        return {"error": "sentence-transformers not available"}

    speeches = debate_log.get("speeches", [])

    if len(speeches) < 2:
        return {"avg_pairwise_similarity": 0, "intra_team_sim": 0, "inter_team_sim": 0}

    texts = [s.get("text", "")[:1000] for s in speeches]  # truncate for efficiency
    sides = [s.get("side", "") for s in speeches]

    embeddings = embedder.encode(texts, convert_to_tensor=True)
    sim_matrix = util.cos_sim(embeddings, embeddings).cpu().numpy()

    # Average pairwise similarity (excluding self)
    n = len(texts)
    total_sim = 0
    count = 0
    intra_sim = 0
    intra_count = 0
    inter_sim = 0
    inter_count = 0

    for i in range(n):
        for j in range(i + 1, n):
            sim = float(sim_matrix[i][j])
            total_sim += sim
            count += 1

            if sides[i] == sides[j]:
                intra_sim += sim
                intra_count += 1
            else:
                inter_sim += sim
                inter_count += 1

    return {
        "avg_pairwise_similarity": round(_safe_div(total_sim, count), 4),
        "intra_team_similarity": round(_safe_div(intra_sim, intra_count), 4),
        "inter_team_similarity": round(_safe_div(inter_sim, inter_count), 4),
        "diversity_score": round(1 - _safe_div(total_sim, count), 4),
    }


def _empty_dynamics():
    return {
        "total_agents": 0,
        "total_sentences": 0,
        "type_token_ratio": 0,
        "avg_sentences_per_agent": 0,
    }


###############################################################
# §6 — SYSTEM COMPARISON SUMMARY
###############################################################

def compute_comparison_summary(debate_log):
    """
    Aggregate all metrics into a single flat dict for cross-system comparison.

    Returns:
        Dict with all key metrics suitable for tabulation
    """

    metadata = debate_log.get("metadata", {})
    judge = debate_log.get("judge", {}) or {}
    posthoc = debate_log.get("posthoc_factcheck", {}) or {}

    factual = compute_factual_metrics(debate_log)
    reasoning = compute_reasoning_metrics(debate_log)
    governance = compute_governance_metrics(debate_log)
    dynamics = compute_dynamics_metrics(debate_log)
    evolution = compute_evolution_metrics(debate_log)

    # Extract high-level judge scores
    scores = reasoning.get("judge_scores", {})
    aff_scores = scores.get("aff", {})
    neg_scores = scores.get("neg", {})

    # Extract Best Debater name
    best_debater_text = judge.get("best_debater", "")
    best_debater = "N/A"
    if "BEST DEBATER:" in best_debater_text:
        match = re.search(r"BEST DEBATER:\s*\[?(\w+-\d+)\]?", best_debater_text)
        if match:
            best_debater = match.group(1)

    return {
        # Identifiers
        "config_id": metadata.get("config_id", "unknown"),
        "topic": metadata.get("topic", "unknown"),
        "agents_count": metadata.get("agents_count", 0),
        "moderator_active": metadata.get("enable_moderator", False),
        "wall_clock_seconds": metadata.get("wall_clock_seconds", 0),

        # Factual
        "claims_total": factual["claims_total"],
        "factual_accuracy": factual["factual_accuracy"],
        "hallucination_rate": factual["hallucination_rate"],

        # Reasoning (Proxies)
        "avg_speech_length": reasoning["avg_speech_length"],
        "citation_density": reasoning["citation_density_per_100w"],
        "evidence_grounding_ratio": reasoning["evidence_grounding_ratio"],
        "rebuttal_rate": reasoning["rebuttal_rate"],

        # Reasoning (Judge Scores - AFF)
        "judge_aff_coherence": aff_scores.get("coherence", 0),
        "judge_aff_evidence": aff_scores.get("evidence", 0),
        "judge_aff_rebuttal": aff_scores.get("rebuttal", 0),
        "judge_aff_diversity": aff_scores.get("diversity", 0),
        "judge_aff_persuasiveness": aff_scores.get("persuasiveness", 0),

        # Reasoning (Judge Scores - NEG)
        "judge_neg_coherence": neg_scores.get("coherence", 0),
        "judge_neg_evidence": neg_scores.get("evidence", 0),
        "judge_neg_rebuttal": neg_scores.get("rebuttal", 0),
        "judge_neg_diversity": neg_scores.get("diversity", 0),
        "judge_neg_persuasiveness": neg_scores.get("persuasiveness", 0),

        # Verdict
        "best_debater": best_debater,

        # Governance
        "regeneration_count": governance["regeneration_count"],
        "regeneration_rate": governance.get("regeneration_rate", 0),
        "epistemic_correction_delta": governance.get("epistemic_correction_delta", 0),
        "contradiction_reduction_after_regen": governance.get(
            "contradiction_reduction_after_regen", 0
        ),

        # Dynamics
        "type_token_ratio": dynamics.get("type_token_ratio", 0),

        # Final-output factual reliability
        "final_supported_rate": posthoc.get("supported_rate", 0),
        "final_contradiction_rate": posthoc.get("contradiction_rate", 0),
        "final_unverifiable_rate": posthoc.get("unverifiable_rate", 0),
        "final_claim_density": posthoc.get("claim_density_per_100w", 0),

        # Evolution
        "factual_accuracy_delta": evolution.get("convergence", {}).get(
            "factual_accuracy_delta", 0
        ),
        "rebuttal_rate_delta": evolution.get("convergence", {}).get(
            "rebuttal_rate_delta", 0
        ),
    }


###############################################################
# UTILITY
###############################################################

def _safe_div(numerator, denominator):
    """Safe division returning 0 when denominator is 0."""
    if denominator == 0:
        return 0.0
    return round(numerator / denominator, 4)
