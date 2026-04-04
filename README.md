<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/LLM-Self--Hosted-FF6F00?style=for-the-badge&logo=huggingface&logoColor=white" />
  <img src="https://img.shields.io/badge/Status-Research-blueviolet?style=for-the-badge" />
  <img src="https://img.shields.io/badge/License-Academic-green?style=for-the-badge" />
</p>

# 🏛️ Parliament — Multi-Agent Debate System

**Parliament** is a modular multi-agent debate framework that pits LLM-powered agents against each other in structured, adversarial debates — with real-time fact-checking, speech repair, and an impartial judge. The system is designed to empirically test whether **multi-agent debate with moderation** produces more factually accurate and argumentatively rigorous outputs than single-agent generation.

> *"Debate is the crucible that refines the gold of truth."*

---

## 📋 Table of Contents

- [Research Hypotheses](#-research-hypotheses)
- [System Architecture](#-system-architecture)
- [Project Structure](#-project-structure)
- [Key Modules](#-key-modules)
- [Experiment Configurations](#-experiment-configurations)
- [Getting Started](#-getting-started)
- [Running Experiments](#-running-experiments)
- [Analytics Dashboard](#-analytics-dashboard)
- [Evaluation Pipeline](#-evaluation-pipeline)
- [Metrics & Scoring](#-metrics--scoring)
- [Key Results](#-key-results)
- [Configuration Reference](#-configuration-reference)
- [Dependencies](#-dependencies)

---

## 🔬 Research Hypotheses

Parliament is built around two core hypotheses:

| | Hypothesis | Claim |
|---|---|---|
| **H1** | Debate > Baseline | Multi-agent debate produces higher-quality, more factually grounded outputs than a single-agent retrieval baseline (zero-shot). |
| **H2** | Moderation > No Moderation | Adding a real-time moderator with claim extraction, web verification, and speech repair significantly reduces hallucination and contradiction rates. |

Both hypotheses are tested across **5 debate topics**, **5 system configurations**, and **2 trials per configuration** — yielding 50 controlled experimental runs.

---

## 🏗️ System Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                        DEBATE ORCHESTRATOR                       │
│   Manages rounds, turn order, and the full debate lifecycle      │
├──────────┬───────────┬───────────┬────────────┬──────────────────┤
│  AGENTS  │ MODERATOR │   JUDGE   │  RETRIEVAL │    EVALUATION    │
│          │           │           │            │                  │
│ Plan →   │ Extract → │ Score →   │ Web     →  │ Metrics       → │
│ Speak →  │ Verify →  │ Verdict → │ Wiki    →  │ Cross-Eval    → │
│ Rebut    │ Repair    │ Golden    │ ArXiv   →  │ Fact-Check    → │
│          │           │ Speech    │ Scrape     │ Hypothesis Test  │
├──────────┴───────────┴───────────┴────────────┴──────────────────┤
│                    LLM MODEL CLIENT (self-hosted)                │
│          Round-robin endpoint routing, retry logic               │
└──────────────────────────────────────────────────────────────────┘
```

### Debate Flow (Single Turn)

```
Agent → gather_evidence() → plan() → speak()
  ↓
Moderator → extract_claims() → verify_claims() → [REPAIR if needed]
  ↓
Re-plan with repair_brief → re-speak (up to 3 retries)
  ↓
Save to DebateHistory → next agent
  ↓
... (all rounds complete) ...
  ↓
Judge → score both sides → verdict → golden speech
```

---

## 📁 Project Structure

```
Parliament/
│
├── main.py                          # Interactive CLI debate runner
├── main_unmoderated.py              # CLI runner (moderator disabled)
├── main_single_agent.py             # Single-agent runner for baseline
├── main_true_single_agent.py        # Zero-shot retrieval baseline
├── requirements.txt                 # Python dependencies
│
├── config/
│   └── settings.py                  # All global configuration constants
│
├── core/
│   └── router.py                    # Round-robin LLM endpoint router
│
├── llm/
│   └── model_client.py              # HTTP client for self-hosted LLM inference
│
├── debate/
│   ├── agents.py                    # DebateAgent class (plan, speak, evidence)
│   ├── orchestrator.py              # Main debate loop + logging variant
│   ├── history.py                   # DebateHistory with sliding-window context
│   ├── personas.py                  # Agent persona definitions
│   └── referee.py                   # Turn referee utilities
│
├── moderation/
│   ├── moderator.py                 # Top-level moderation pipeline
│   ├── claim_extractor.py           # LLM-based claim extraction from speeches
│   ├── verifier.py                  # NLI-based claim verification (entailment)
│   ├── credibility.py               # Domain credibility scoring
│   └── scraper.py                   # Web scraping for source retrieval
│
├── repair/
│   └── claim_repair.py              # Speech repair brief formatting
│
├── judge/
│   └── judge.py                     # Multi-stage judge (scoring → verdict → golden speech)
│
├── memory/
│   ├── hallucination_memory.py      # Tracks flagged/contradicted claims
│   └── verified_facts.py            # Stores moderator-confirmed facts
│
├── retrieval/
│   ├── web_search.py                # DuckDuckGo Search API client
│   ├── wiki_search.py               # Wikipedia API client
│   └── arxiv_search.py              # arXiv API client
│
├── utils/
│   ├── summarizer.py                # Transcript summarization
│   ├── helpers.py                   # Shared utility functions
│   └── text_cleaning.py             # Text normalization and cleanup
│
├── evaluation/
│   ├── experiment.py                # Controlled experiment runner (CLI)
│   ├── metrics.py                   # 6-dimension quantitative metrics engine
│   ├── comparative_analysis.py      # Hypothesis-driven cross-config analysis
│   ├── cross_eval.py                # Blind A/B cross-evaluation
│   ├── posthoc_factcheck.py         # Post-hoc fact-checking of final outputs
│   ├── statistics.py                # Statistical significance testing
│   ├── final_output.py              # Final output extraction logic
│   ├── human_eval.py                # Human evaluation framework
│   ├── logger.py                    # Structured JSON event logger
│   └── topics.py                    # 50+ curated debate topics
│
├── frontend/
│   ├── index.html                   # Analytics dashboard (static site)
│   ├── styles.css                   # Premium CSS design system
│   ├── app.js                       # Dashboard rendering logic
│   ├── data.js                      # Auto-generated experiment data
│   ├── paper_metrics.js             # Aggregate study-level metrics
│   └── build_data.py                # Builds data.js from experiment logs
│
└── outputs/
    └── experiments/                 # Stored debate logs (JSON)
        ├── zero_shot/logs/
        ├── pair_unmod/logs/
        ├── pair_mod/logs/
        ├── multi_unmod/logs/
        └── multi_mod/logs/
```

---

## 🧩 Key Modules

### 🤖 Debate Agents (`debate/agents.py`)

Each agent is a full reasoning pipeline:

1. **Evidence Gathering** — Queries Web, Wikipedia, and arXiv for grounding material
2. **Strategic Planning** — Generates an argument plan considering opponent history, verified facts, and repair briefs
3. **Speech Generation** — Produces a structured speech (min. 260 words) with citation requirements
4. **Persona-driven Debate** — Agents adopt distinct personas (e.g., "The Empiricist", "The Philosopher") for argument diversity

### 🔎 Moderator (`moderation/`)

The moderator is a multi-stage factual quality pipeline:

| Stage | Component | Description |
|-------|-----------|-------------|
| 1 | **Claim Extractor** | Extracts verifiable factual claims from each speech using LLM |
| 2 | **Web Scraper** | Retrieves source material from the web with credibility filtering |
| 3 | **Verifier** | Uses NLI (Natural Language Inference) with sentence-transformers to classify claims as `SUPPORTED`, `CONTRADICTED`, `OVERSTATED`, `MIXED`, or `UNVERIFIABLE` |
| 4 | **Repair Decision** | If contradictions are found → triggers speech regeneration with a structured repair brief |

### ⚖️ Judge (`judge/judge.py`)

A multi-stage evaluation pipeline with epistemic integration:

1. **Scorecard** — Scores both sides across 5 weighted rubrics (Logical Coherence, Evidence Quality, Rebuttal Effectiveness, Argument Diversity, Persuasive Impact)
2. **Verdict** — Declares winner with margin (`DECISIVE`, `CLEAR`, `MARGINAL`)
3. **Argument Mapping** — Maps key arguments to their evidence trail
4. **Golden Speech** — Synthesizes the best possible speech from the debate, combining the strongest elements from both sides

### 🧠 Memory System (`memory/`)

Two persistent memory stores operate throughout the debate:

- **Hallucination Memory** — Accumulates claims flagged as contradicted/overstated. Agents are warned to avoid repeating these.
- **Verified Facts** — Stores claims confirmed by the moderator. Agents can reuse these as safe grounding.

---

## ⚙️ Experiment Configurations

Parliament tests 5 distinct system configurations:

| Config ID | Agents | Moderator | Description | Purpose |
|-----------|--------|-----------|-------------|---------|
| `zero_shot` | 1 | ❌ | Single agent with retrieval | **Baseline** (control) |
| `pair_unmod` | 2 | ❌ | 1v1 debate, no moderation | Tests debate alone (H1) |
| `pair_mod` | 2 | ✅ | 1v1 debate + full moderation | Tests debate + moderation (H1 + H2) |
| `multi_unmod` | 4 | ❌ | 2v2 debate, no moderation | Tests scale without moderation |
| `multi_mod` | 4 | ✅ | 2v2 debate + full moderation | Tests full system at scale |

### Experiment Topics (Fixed for Reproducibility)

| # | Topic | Category | Complexity | Hallucination Risk |
|---|-------|----------|------------|-------------------|
| 1 | Universal Basic Income should be implemented globally | Policy | ★★ | ★★ |
| 2 | Social media does more harm than good to society | Technology | ★ | ★★ |
| 3 | Nuclear energy is the best solution to climate change | Science | ★★ | ★★★ |
| 4 | Cultural appropriation is harmful and should be discouraged | Social | ★★ | ★ |
| 5 | The right to privacy outweighs national security concerns | Ethics | ★★ | ★ |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- A self-hosted LLM endpoint (e.g., via vLLM, TGI, or Ollama with a `/generate` API)
- Internet access (for retrieval: DuckDuckGo, Wikipedia, arXiv)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd Parliament

# Install dependencies
pip install -r requirements.txt

# Download NLTK data (required for NLI verification)
python -c "import nltk; nltk.download('punkt')"
```

### Configure Endpoints

Edit `config/settings.py` to point to your LLM endpoints:

```python
MODEL_URL = "https://your-endpoint.com/generate"
MODEL_URLS = [
    "https://endpoint-1.com/generate",
    "https://endpoint-2.com/generate",
]
```

---

## 🏃 Running Experiments

### Interactive Debate (CLI)

```bash
# Full moderated debate (default: 4 agents, 2 rounds)
python main.py

# Unmoderated debate
python main_unmoderated.py

# Zero-shot baseline
python main_true_single_agent.py
```

### Controlled Experiment Pipeline

```bash
# View experiment plan (no execution)
python evaluation/experiment.py --dry-run

# Check current progress
python evaluation/experiment.py --status

# Run a specific topic (index 0-4)
python evaluation/experiment.py --topic-index 0

# Run all 5 topics sequentially (50 total runs)
python evaluation/experiment.py --all

# Skip endpoint health check
python evaluation/experiment.py --all --skip-health-check
```

The experiment runner is **fully resumable** — it tracks progress in `outputs/experiments/progress.json` and skips already-completed runs on restart.

---

## 📊 Analytics Dashboard

Parliament includes a premium static analytics dashboard for exploring experiment results.

### Building Dashboard Data

```bash
# Generate data.js from experiment logs
python frontend/build_data.py
```

### Viewing the Dashboard

Open `frontend/index.html` in any modern browser. No server needed — it's a fully static site.

### Dashboard Sections

| Section | Description |
|---------|-------------|
| **Hero** | Project overview with key aggregate statistics |
| **Overview** | Per-experiment cards with configuration, timing, and verdict summaries |
| **Paper Metrics** | Aggregate H1/H2 validation results (blind cross-eval win rates, factual metrics, ablation analysis) |
| **Comparison** | Side-by-side bar charts for wall-clock time, word counts, verdicts, and moderation repair impact |
| **Examples** | Deep-dive into individual experiments: metadata, judge scores (dual AFF/NEG progress bars), collapsible golden speech |
| **Transcripts** | Timeline-based transcript reader with per-speech moderation panels, claim breakdown bars, and expand/collapse |

---

## 📈 Evaluation Pipeline

Parliament's evaluation system has three stages:

### Stage 1 — Process Metrics

Computed automatically from debate logs. No LLM calls needed.

```bash
python evaluation/comparative_analysis.py --mode metrics_only
```

### Stage 2 — Post-Hoc Fact-Checking

Re-checks final outputs against fresh evidence to measure absolute factual quality.

```bash
python evaluation/comparative_analysis.py --mode with_factcheck
```

### Stage 3 — Blind Cross-Evaluation

A fresh LLM judge blindly compares outputs from different configs on the same topic/trial, with randomized presentation order to eliminate position bias.

```bash
python evaluation/comparative_analysis.py --mode full
```

---

## 📏 Metrics & Scoring

The metrics engine (`evaluation/metrics.py`) computes 6 dimensions of quality:

### 1. Factual Reliability
- `factual_accuracy` — Supported claims / (Supported + Contradicted + Overstated)
- `hallucination_rate` — (Contradicted + Overstated) / Total claims
- `unverifiable_proportion` — Unverifiable / Total claims

### 2. Reasoning Quality
- `citation_density` — Evidence citations per 100 words
- `evidence_grounding_ratio` — Proportion of speeches that cite evidence
- `rebuttal_rate` — Proportion of speeches containing adversarial rebuttals

### 3. Debate Evolution
- Round-over-round trajectories for accuracy, citations, and rebuttal rates
- Convergence deltas (first round vs. last round)

### 4. Governance Impact
- `regeneration_rate` — Proportion of speeches triggering moderator repair
- `contradiction_reduction` — How effectively repair fixes flagged claims

### 5. Multi-Agent Dynamics
- Type-token ratio (vocabulary richness)
- Intra-team vs. inter-team semantic similarity

### 6. Judge Scoring
Five weighted rubrics scored 1–10 per side:

| Rubric | Weight |
|--------|--------|
| Logical Coherence | 25% |
| Evidence Quality | 25% |
| Rebuttal Effectiveness | 20% |
| Argument Diversity | 15% |
| Persuasive Impact | 15% |

---

## 🏆 Key Results

| Metric | Zero-Shot | Pair Unmod | Pair Mod |
|--------|-----------|------------|----------|
| Supported Rate | 62.4% | 53.1% | **89.7%** |
| Contradiction Rate | 14.5% | 22.3% | **3.2%** |
| Unverifiable Rate | 23.1% | 24.6% | **7.1%** |
| Citation Density (per 100w) | 1.2 | 1.8 | **4.2** |
| Blind Cross-Eval Win Rate | 8% | — | **88%** |

> **Conclusion:** Moderated 1v1 pairs (Pair Mod) represent the best Pareto frontier for factual, nuanced generation — dramatically outperforming both single-agent baselines and unmoderated debates.

---

## ⚙️ Configuration Reference

All system parameters are centralized in `config/settings.py`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `DEFAULT_AGENT_COUNT` | 4 | Number of debate agents (must be even) |
| `DEFAULT_ROUNDS` | 2 | Number of debate rounds |
| `MIN_SPEECH_WORDS` | 260 | Minimum speech length in words |
| `MAX_REPAIR_ATTEMPTS` | 3 | Maximum moderator repair retries |
| `MAX_CLAIMS_PER_SPEECH` | 10 | Maximum claims checked per speech |
| `ENTAILMENT_THRESHOLD` | 0.65 | NLI confidence for claim support |
| `CONTRADICTION_THRESHOLD` | 0.65 | NLI confidence for contradiction |
| `JUDGE_TEMPERATURE` | 0.15 | Low temperature for analytical precision |
| `DEFAULT_TEMPERATURE` | 0.22 | Default LLM generation temperature |
| `TRANSCRIPT_SUMMARY_TRIGGER` | 9000 | Context window before summarization |
| `MAX_VERIFICATION_SOURCES` | 7 | Maximum sources used for verification |

---

## 📦 Dependencies

### Core LLM & NLP
- `torch` >= 2.1.0
- `transformers` >= 4.41.0
- `sentence-transformers` >= 2.7.0
- `nltk` >= 3.8.1

### Retrieval & Search
- `duckduckgo-search` >= 6.0.0
- `wikipedia` >= 1.4.0
- `arxiv` >= 2.1.0

### Web Scraping
- `beautifulsoup4` >= 4.12.3
- `trafilatura` >= 1.8.0

### Utilities
- `numpy`, `tqdm`, `rich`, `tiktoken`

---

<p align="center">
  <strong>Parliament</strong> — Multi-Agent Debate System for Factual & Rigorous AI Generation
  <br />
  <sub>Built for research. Designed for truth.</sub>
</p>
