// Structured paper metrics extracted from Parliament.docx.
// This is separate from per-run debate logs because these values are
// aggregate study-level results, not single-trial measurements.
const PAPER_METRICS = {
  source: "Parliament.docx",
  blindCrossEvaluation: {
    title: "Blind Cross-Evaluation Results (Pair Moderated vs. Zero-Shot)",
    scope: "50 total matches averaged across all domains",
    pairModeratedWinRate: 88,
    zeroShotWinRate: 8,
    tieRate: 4,
    meanScoreDelta: 2.45,
    rubricDeltas: [
      {
        label: "Counterargument Handling",
        zeroShot: 3.4,
        pairModerated: 8.1,
        delta: 4.7,
      },
      {
        label: "Argument Depth & Nuance",
        zeroShot: 5.2,
        pairModerated: 7.9,
        delta: 2.7,
      },
      {
        label: "Logical Coherence",
        zeroShot: 6.8,
        pairModerated: 8.4,
        delta: 1.6,
      },
    ],
  },
  factualMetrics: {
    title: "Post-Hoc Factual Metrics",
    scope: "Averaged across 100 speeches",
    metrics: [
      {
        label: "Supported Rate",
        direction: "up",
        values: {
          zero_shot: 62.4,
          pair_unmod: 53.1,
          pair_mod: 89.7,
        },
        unit: "%",
      },
      {
        label: "Contradiction Rate",
        direction: "down",
        values: {
          zero_shot: 14.5,
          pair_unmod: 22.3,
          pair_mod: 3.2,
        },
        unit: "%",
      },
      {
        label: "Unverifiable Rate",
        direction: "down",
        values: {
          zero_shot: 23.1,
          pair_unmod: 24.6,
          pair_mod: 7.1,
        },
        unit: "%",
      },
      {
        label: "Overstated Claims",
        direction: "down",
        values: {
          zero_shot: 18.2,
          pair_unmod: 31.4,
          pair_mod: 5.5,
        },
        unit: "%",
      },
      {
        label: "Citation Density (per 100w)",
        direction: "up",
        values: {
          zero_shot: 1.2,
          pair_unmod: 1.8,
          pair_mod: 4.2,
        },
        unit: "",
      },
    ],
    highlights: [
      "42% of first-draft moderated speeches tripped the moderator contradiction threshold.",
      "Contradicting claims were revised out on the next attempt 91% of the time.",
    ],
  },
  multiAgentAblation: {
    title: "Multi-Agent vs Pair Ablation (2v2 vs 1v1)",
    argumentDiversityDelta: 0.8,
    wallClockPenaltyMultiplier: 3.4,
    conclusion:
      "Moderated 1v1 pairs represent the best Pareto frontier for factual, nuanced generation.",
  },
};
