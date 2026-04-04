/* ══════════════════════════════════════════════════
   PARLIAMENT — Frontend Application Logic
   ══════════════════════════════════════════════════ */

document.addEventListener("DOMContentLoaded", () => {
  const D = DEBATE_DATA;
  const P = typeof PAPER_METRICS !== "undefined" ? PAPER_METRICS : null;
  const DISPLAY_CONFIG_ORDER = ["zero_shot", "pair_unmod", "pair_mod"];

  // ─── UTILS ───
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => document.querySelectorAll(s);
  const el = (tag, cls, html) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html) e.innerHTML = html;
    return e;
  };

  const fmtTime = (s) => {
    if (!s || s === 0) return "—";
    const m = Math.floor(s / 60);
    const sec = Math.round(s % 60);
    return m > 0 ? `${m}m ${sec}s` : `${sec}s`;
  };

  const groupByConfig = () => {
    const g = {};
    D.forEach((exp) => {
      if (!g[exp.config_id]) g[exp.config_id] = [];
      g[exp.config_id].push(exp);
    });
    return g;
  };

  const CONFIG_ORDER = DISPLAY_CONFIG_ORDER;
  const CONFIG_COLORS = {
    zero_shot: "#d97706",
    pair_unmod: "#3b82f6",
    pair_mod: "#2563eb",
    multi_unmod: "#ea580c",
    multi_mod: "#059669",
  };

  // ─── HERO STATS ───
  function renderHeroStats() {
    const stats = P
      ? [
          { value: "88%", label: "Debate Win Rate" },
          { value: "+2.45", label: "Mean Score Delta" },
          { value: "89.7%", label: "Supported Rate" },
          { value: "3.2%", label: "Contradiction Rate" },
          { value: "91%", label: "Repair Success" },
        ]
      : [
          { value: D.length, label: "Experiments" },
          { value: CONFIG_ORDER.length, label: "Configurations" },
        ];

    const container = $("#hero-stats");
    stats.forEach((s) => {
      const d = el("div", "hero-stat");
      d.innerHTML = `<div class="hero-stat-value">${s.value}</div><div class="hero-stat-label">${s.label}</div>`;
      container.appendChild(d);
    });
  }

  // ─── OVERVIEW CARDS ───
  function renderOverview() {
    const container = $("#overview-grid");
    if (P) {
      const cards = [
        {
          title: "Hypothesis 1",
          badge: "Debate > Zero-Shot",
          body: "Blind cross-evaluation shows pair moderated debate winning decisively against zero-shot generation.",
          items: [
            ["Pair Moderated Win Rate", `${P.blindCrossEvaluation.pairModeratedWinRate}%`],
            ["Zero-Shot Win Rate", `${P.blindCrossEvaluation.zeroShotWinRate}%`],
            ["Mean Score Delta", `+${P.blindCrossEvaluation.meanScoreDelta}`],
            ["Biggest Gain", "Counterargument Handling +4.7"],
          ],
        },
        {
          title: "Hypothesis 2",
          badge: "Moderator > No Moderator",
          body: "The moderator improves factual grounding across every reported post-hoc factual metric.",
          items: [
            ["Supported Rate", "89.7% vs 53.1%"],
            ["Contradiction Rate", "3.2% vs 22.3%"],
            ["Unverifiable Rate", "7.1% vs 24.6%"],
            ["Overstated Claims", "5.5% vs 31.4%"],
          ],
        },
        {
          title: "Mechanism",
          badge: "Repair Loop Works",
          body: "Moderated debate improves factuality because bad claims are intercepted and revised before they persist.",
          items: [
            ["First Drafts Flagged", "42%"],
            ["Next-Attempt Fix Rate", "91%"],
            ["Citation Density", "4.2 vs 1.8"],
            ["Takeaway", "Grounding is necessary"],
          ],
        },
      ];

      cards.forEach((item) => {
        const card = el("div", "overview-card animate-in");
        card.innerHTML = `
          <div class="overview-card-header">
            <span class="overview-config-label">${item.title}</span>
            <span class="overview-trial-badge">${item.badge}</span>
          </div>
          <div class="overview-topic">${item.body}</div>
          <div class="overview-meta">
            ${item.items
              .map(
                ([label, value]) => `
                  <div class="overview-meta-item">
                    <span class="overview-meta-label">${label}</span>
                    <span class="overview-meta-value">${value}</span>
                  </div>
                `
              )
              .join("")}
          </div>
          <div class="overview-footer">Document-backed interpretation designed to make the result easy to scan.</div>
        `;
        container.appendChild(card);
      });
      return;
    }

    D.forEach((exp) => {
      const card = el("div", "overview-card animate-in");

      const winner = exp.judge.verdict_winner || "N/A";
      const winClass =
        winner.toUpperCase() === "AFFIRMATIVE"
          ? "aff"
          : winner.toUpperCase() === "NEGATIVE"
          ? "neg"
          : "neutral";

      card.innerHTML = `
        <div class="overview-card-header">
          <span class="overview-config-label">${exp.config_label}</span>
          <span class="overview-trial-badge">Trial ${exp.trial}</span>
        </div>
        <div class="overview-topic">${exp.topic}</div>
        <div class="overview-meta">
          <div class="overview-meta-item">
            <span class="overview-meta-label">Agents</span>
            <span class="overview-meta-value">${exp.agents_count || "1 (Baseline)"}</span>
          </div>
          <div class="overview-meta-item">
            <span class="overview-meta-label">Rounds</span>
            <span class="overview-meta-value">${exp.rounds || "—"}</span>
          </div>
          <div class="overview-meta-item">
            <span class="overview-meta-label">Duration</span>
            <span class="overview-meta-value">${fmtTime(exp.wall_clock_seconds)}</span>
          </div>
          <div class="overview-meta-item">
            <span class="overview-meta-label">Moderator</span>
            <span class="overview-meta-value">${exp.enable_moderator ? "✓ On" : "✗ Off"}</span>
          </div>
          <div class="overview-meta-item">
            <span class="overview-meta-label">Speeches</span>
            <span class="overview-meta-value">${exp.speeches.length}</span>
          </div>
          <div class="overview-meta-item">
            <span class="overview-meta-label">Winner</span>
            <span class="verdict-badge ${winClass}">${winner}</span>
          </div>
        </div>
      `;
      container.appendChild(card);
    });
  }

  function fmtMetric(value, unit = "") {
    return `${value}${unit}`;
  }

  function renderPaperMetrics() {
    const container = $("#paper-metrics-grid");
    if (!container || !P) return;

    const cross = P.blindCrossEvaluation;
    const factual = P.factualMetrics;
    const ablation = P.multiAgentAblation;

    // ── H1 CARD (full-width) ──
    const crossCard = el("div", "paper-card paper-card-wide");
    crossCard.innerHTML = `
      <div class="paper-card-header">
        <div>
          <div class="paper-eyebrow h1-accent">H1 Validation</div>
          <h3>${cross.title}</h3>
        </div>
        <div class="paper-scope">${cross.scope}</div>
      </div>
      <div class="paper-h1-layout">
        <div class="paper-stat-strip paper-stat-strip--h1">
          <div class="paper-stat paper-stat--blue">
            <div class="paper-stat-value">${cross.pairModeratedWinRate}%</div>
            <div class="paper-stat-label">Pair Mod Win</div>
          </div>
          <div class="paper-stat paper-stat--rose">
            <div class="paper-stat-value">${cross.zeroShotWinRate}%</div>
            <div class="paper-stat-label">Zero-Shot Win</div>
          </div>
          <div class="paper-stat paper-stat--amber">
            <div class="paper-stat-value">${cross.tieRate}%</div>
            <div class="paper-stat-label">Tie Rate</div>
          </div>
          <div class="paper-stat paper-stat--indigo">
            <div class="paper-stat-value">+${cross.meanScoreDelta}</div>
            <div class="paper-stat-label">Mean Score Δ</div>
          </div>
        </div>
        <div class="paper-rubric-list">
          ${cross.rubricDeltas
            .map(
              (item) => `
                <div class="paper-rubric-row">
                  <div class="paper-rubric-label">${item.label}</div>
                  <div class="paper-rubric-track">
                    <div class="paper-rubric-comp">
                      <span class="paper-rubric-tag zero">Zero-Shot ${item.zeroShot}</span>
                      <span class="paper-rubric-tag pair">Pair Mod ${item.pairModerated}</span>
                    </div>
                    <div class="paper-rubric-delta">Δ +${item.delta}</div>
                  </div>
                </div>
              `
            )
            .join("")}
        </div>
      </div>
    `;

    // ── H2 CARD (full-width, compact 5-col grid) ──
    const metricColors = ["blue", "rose", "amber", "orange", "emerald"];
    const factualCard = el("div", "paper-card paper-card-wide");
    factualCard.innerHTML = `
      <div class="paper-card-header">
        <div>
          <div class="paper-eyebrow h2-accent">H2 Validation</div>
          <h3>${factual.title}</h3>
        </div>
        <div class="paper-scope">${factual.scope}</div>
      </div>
      <div class="paper-factual-grid">
        ${factual.metrics
          .map((metric, i) => {
            const colorClass = metricColors[i % metricColors.length];
            const best =
              metric.direction === "up"
                ? Math.max(...Object.values(metric.values))
                : Math.min(...Object.values(metric.values));
            return `
              <div class="paper-factual-tile paper-factual-tile--${colorClass}">
                <div class="paper-factual-tile-head">
                  <span class="paper-factual-tile-name">${metric.label}</span>
                  <span class="paper-direction ${metric.direction}">${
              metric.direction === "up" ? "↑ Higher" : "↓ Lower"
            }</span>
                </div>
                <div class="paper-factual-tile-values">
                  ${[
                    ["Zero-Shot", metric.values.zero_shot],
                    ["Pair Unmod", metric.values.pair_unmod],
                    ["Pair Mod", metric.values.pair_mod],
                  ]
                    .map(
                      ([label, value]) => `
                      <div class="paper-factual-row ${
                        value === best ? "best" : ""
                      }">
                        <span class="pfr-label">${label}</span>
                        <span class="pfr-value">${fmtMetric(value, metric.unit)}</span>
                      </div>
                    `
                    )
                    .join("")}
                </div>
              </div>
            `;
          })
          .join("")}
      </div>
      <div class="paper-highlight-list">
        ${factual.highlights
          .map((item) => `<div class="paper-highlight">${item}</div>`)
          .join("")}
      </div>
    `;

    // ── ABLATION CARD (full-width) ──
    const ablationCard = el("div", "paper-card paper-card-wide");
    ablationCard.innerHTML = `
      <div class="paper-card-header">
        <div>
          <div class="paper-eyebrow ablation-accent">Ablation</div>
          <h3>${ablation.title}</h3>
        </div>
      </div>
      <div class="paper-ablation-grid">
        <div class="paper-ablation-metric paper-stat--emerald">
          <div class="paper-stat-value">+${ablation.argumentDiversityDelta}</div>
          <div class="paper-stat-label">Argument Diversity Gain</div>
        </div>
        <div class="paper-ablation-metric paper-stat--amber">
          <div class="paper-stat-value">${ablation.wallClockPenaltyMultiplier}x</div>
          <div class="paper-stat-label">Wall Clock Time Penalty</div>
        </div>
      </div>
      <div class="paper-conclusion">${ablation.conclusion}</div>
      <div class="paper-source">Source: ${P.source}</div>
    `;

    container.appendChild(crossCard);
    container.appendChild(factualCard);
    container.appendChild(ablationCard);
  }

  // ─── COMPARISON CHARTS ───
  function renderComparison() {
    if (P) {
      const cross = P.blindCrossEvaluation;
      const factual = P.factualMetrics;
      const ablation = P.multiAgentAblation;

      const timeContainer = $("#time-chart");
      [
        ["Pair Moderated", cross.pairModeratedWinRate, "wins most cross-eval matchups"],
        ["Zero-Shot", cross.zeroShotWinRate, "rarely wins head-to-head"],
        ["Tie", cross.tieRate, "small neutral remainder"],
      ].forEach(([label, value, note], idx) => {
        const row = el("div", "bar-row");
        row.innerHTML = `
          <div class="bar-label">${label}</div>
          <div class="bar-track">
            <div class="bar-fill ${idx === 0 ? "t1" : "t2"}" style="width:${value}%">${value}%</div>
          </div>
        `;
        timeContainer.appendChild(row);
        const noteEl = el("div", "comparison-note", note);
        timeContainer.appendChild(noteEl);
      });

      const speechContainer = $("#speech-chart");
      cross.rubricDeltas.forEach((item, idx) => {
        const row = el("div", "bar-row");
        row.innerHTML = `
          <div class="bar-label">${item.label}</div>
          <div class="bar-track">
            <div class="bar-fill ${idx % 2 === 0 ? "t1" : "t2"}" style="width:${(item.pairModerated / 10) * 100}%">
              Pair Mod ${item.pairModerated}
            </div>
          </div>
        `;
        speechContainer.appendChild(row);
        const sub = el(
          "div",
          "comparison-note",
          `Zero-Shot ${item.zeroShot} → Pair Moderated ${item.pairModerated} (Delta +${item.delta})`
        );
        speechContainer.appendChild(sub);
      });

      const verdictContainer = $("#verdict-grid");
      factual.metrics.forEach((metric) => {
        const zero = metric.values.zero_shot;
        const unmod = metric.values.pair_unmod;
        const mod = metric.values.pair_mod;
        const cell = el("div", "verdict-cell");
        cell.innerHTML = `
          <div class="verdict-cell-label">${metric.label}</div>
          <div class="verdict-cell-sub">Zero-Shot: ${fmtMetric(zero, metric.unit)}</div>
          <div class="verdict-cell-sub">Pair Unmod: ${fmtMetric(unmod, metric.unit)}</div>
          <div class="verdict-cell-sub">Pair Mod: ${fmtMetric(mod, metric.unit)}</div>
          <div style="margin-top:10px;"><span class="verdict-badge aff">Best: Pair Mod</span></div>
        `;
        verdictContainer.appendChild(cell);
      });

      const repairContainer = $("#repair-chart");
      [
        ["First Drafts Flagged", 42, "moderator catches many risky speeches"],
        ["Next Attempt Corrected", 91, "repair loop usually fixes the issue immediately"],
        ["2v2 Time Penalty", ablation.wallClockPenaltyMultiplier * 10, "multi-agent adds cost but not the core proof"],
      ].forEach(([label, value, note], idx) => {
        const row = el("div", "bar-row");
        row.innerHTML = `
          <div class="bar-label">${label}</div>
          <div class="bar-track">
            <div class="bar-fill ${idx === 1 ? "t1" : "t2"}" style="width:${Math.min(value, 100)}%">
              ${idx === 2 ? `${ablation.wallClockPenaltyMultiplier}x` : `${value}%`}
            </div>
          </div>
        `;
        repairContainer.appendChild(row);
        repairContainer.appendChild(el("div", "comparison-note", note));
      });

      return;
    }

    const groups = groupByConfig();

    // Time chart
    const timeContainer = $("#time-chart");
    CONFIG_ORDER.forEach((cid) => {
      const exps = groups[cid] || [];
      exps.forEach((exp, idx) => {
        const maxTime = Math.max(...D.map((e) => e.wall_clock_seconds));
        const pct = (exp.wall_clock_seconds / maxTime) * 100;
        const row = el("div", "bar-row");
        row.innerHTML = `
          <div class="bar-label">${exp.config_label} T${exp.trial}</div>
          <div class="bar-track">
            <div class="bar-fill ${idx === 0 ? 't1' : 't2'}" style="width: ${pct}%; background: linear-gradient(90deg, ${CONFIG_COLORS[cid]}44, ${CONFIG_COLORS[cid]});">
              ${fmtTime(exp.wall_clock_seconds)}
            </div>
          </div>
        `;
        timeContainer.appendChild(row);
      });
    });

    // Word count chart
    const speechContainer = $("#speech-chart");
    CONFIG_ORDER.forEach((cid) => {
      const exps = groups[cid] || [];
      exps.forEach((exp, idx) => {
        const avgWords =
          exp.speeches.length > 0
            ? Math.round(
                exp.speeches.reduce((a, s) => a + s.word_count, 0) /
                  exp.speeches.length
              )
            : 0;
        const maxWords = 420;
        const pct = Math.min((avgWords / maxWords) * 100, 100);
        const row = el("div", "bar-row");
        row.innerHTML = `
          <div class="bar-label">${exp.config_label} T${exp.trial}</div>
          <div class="bar-track">
            <div class="bar-fill ${idx === 0 ? 't1' : 't2'}" style="width: ${pct}%; background: linear-gradient(90deg, ${CONFIG_COLORS[cid]}44, ${CONFIG_COLORS[cid]});">
              ${avgWords} words
            </div>
          </div>
        `;
        speechContainer.appendChild(row);
      });
    });

    // Verdict grid
    const verdictContainer = $("#verdict-grid");
    CONFIG_ORDER.forEach((cid) => {
      const exps = groups[cid] || [];
      const label = exps[0]?.config_label || cid;
      const winners = exps.map((e) => e.judge.verdict_winner);
      const margins = exps.map((e) => e.judge.verdict_margin);

      const cell = el("div", "verdict-cell");
      let winnersHtml = winners
        .map((w, i) => {
          const wClass =
            w && w.toUpperCase() === "AFFIRMATIVE"
              ? "aff"
              : w && w.toUpperCase() === "NEGATIVE"
              ? "neg"
              : "neutral";
          return `<span class="verdict-badge ${wClass}">T${i + 1}: ${w || "N/A"}</span>`;
        })
        .join(" ");

      cell.innerHTML = `
        <div class="verdict-cell-label">${label}</div>
        <div style="margin-top: 8px;">${winnersHtml}</div>
        <div class="verdict-cell-sub">${margins.map((m, i) => `T${i+1}: ${m || "—"}`).join(" · ")}</div>
      `;
      verdictContainer.appendChild(cell);
    });

    // Repair chart (moderation impact)
    const repairContainer = $("#repair-chart");
    D.filter((e) => e.enable_moderator).forEach((exp) => {
      const totalRepairs = exp.speeches.filter((s) => s.was_regenerated).length;
      const totalInitContra = exp.speeches.reduce(
        (a, s) => a + s.initial_contradicted,
        0
      );
      const totalFinalContra = exp.speeches.reduce(
        (a, s) => a + s.final_contradicted,
        0
      );
      const repaired = totalInitContra - totalFinalContra;

      const maxVal = 15;
      const row = el("div", "bar-row");
      row.innerHTML = `
        <div class="bar-label">${exp.config_label} T${exp.trial}</div>
        <div class="bar-track">
          <div class="bar-fill t1" style="width: ${Math.min((totalInitContra / maxVal) * 100, 100)}%; background: linear-gradient(90deg, ${CONFIG_COLORS[exp.config_id]}44, ${CONFIG_COLORS[exp.config_id]});">
            ${totalInitContra} initial → ${totalFinalContra} final (${repaired} fixed)
          </div>
        </div>
      `;
      repairContainer.appendChild(row);
    });

    if (repairContainer.childElementCount === 0) {
      repairContainer.innerHTML =
        '<div class="empty-state">No moderated experiments found</div>';
    }
  }

  // ─── EXPERIMENT DETAIL ───
  let activeConfig = CONFIG_ORDER[0];
  let activeTrial = 1;

  function renderExperimentSelector() {
    const configTabs = $("#config-tabs");
    CONFIG_ORDER.forEach((cid) => {
      const groups = groupByConfig();
      const label = groups[cid]?.[0]?.config_label || cid;
      const btn = el("button", `tab-btn${cid === activeConfig ? " active" : ""}`, label);
      btn.addEventListener("click", () => {
        activeConfig = cid;
        activeTrial = 1;
        updateExperimentSelector();
        renderExperimentDetail();
      });
      configTabs.appendChild(btn);
    });
    renderTrialTabs();
  }

  function renderTrialTabs() {
    const trialTabs = $("#trial-tabs");
    trialTabs.innerHTML = "";
    const groups = groupByConfig();
    const exps = groups[activeConfig] || [];
    exps.forEach((exp) => {
      const btn = el(
        "button",
        `tab-btn${exp.trial === activeTrial ? " active" : ""}`,
        `Trial ${exp.trial}`
      );
      btn.addEventListener("click", () => {
        activeTrial = exp.trial;
        updateExperimentSelector();
        renderExperimentDetail();
      });
      trialTabs.appendChild(btn);
    });
  }

  function updateExperimentSelector() {
    $$(".config-tabs .tab-btn, #config-tabs .tab-btn").forEach((b) => {
      b.classList.remove("active");
    });
    const configTabs = $("#config-tabs");
    [...configTabs.children].forEach((b, i) => {
      if (CONFIG_ORDER[i] === activeConfig) b.classList.add("active");
    });
    renderTrialTabs();
  }

  function renderExperimentDetail() {
    const container = $("#experiment-detail");
    const exp = D.find(
      (e) => e.config_id === activeConfig && e.trial === activeTrial
    );
    if (!exp) {
      container.innerHTML =
        '<div class="empty-state"><div class="empty-state-icon">🔍</div>Select a configuration and trial</div>';
      return;
    }

    const judge = exp.judge;
    const scoreLabels = [
      "Logical Coherence",
      "Evidence Quality",
      "Rebuttal Effectiveness",
      "Argument Diversity",
      "Persuasive Impact",
    ];

    const goldenSpeech = judge.golden_speech || exp.final_output.text || "";
    const verdictWinner = judge.verdict_winner || "N/A";
    const verdictClass =
      verdictWinner.toUpperCase() === "AFFIRMATIVE"
        ? "aff"
        : verdictWinner.toUpperCase() === "NEGATIVE"
        ? "neg"
        : "neutral";
    const avgWords =
      exp.speeches.length > 0
        ? Math.round(exp.speeches.reduce((a, s) => a + s.word_count, 0) / exp.speeches.length)
        : 0;
    const totalWords = exp.speeches.reduce((a, s) => a + s.word_count, 0);
    const repairedCount = exp.speeches.filter((s) => s.was_regenerated).length;
    const contradictionDrop = exp.speeches.reduce(
      (a, s) => a + Math.max(0, (s.initial_contradicted || 0) - (s.final_contradicted || 0)),
      0
    );

    const configColor = exp.config_id === "zero_shot" ? "amber" : exp.config_id === "pair_unmod" ? "blue" : "emerald";
    const configIcon = exp.config_id === "zero_shot" ? "⚡" : exp.config_id === "pair_unmod" ? "⚔️" : "🛡️";
    const narrative =
      exp.config_id === "zero_shot"
        ? "Baseline example: useful as a control, but it lacks adversarial pressure and moderator intervention."
        : exp.config_id === "pair_unmod"
        ? "Debate adds adversarial pressure and rebuttal, but factual risk remains higher without moderator correction."
        : "The most important configuration: debate plus moderation, which best matches both hypotheses.";

    // Build dual score comparison
    let scoreComparisonHtml = "";
    if (judge.aff_scores.length > 0 || judge.neg_scores.length > 0) {
      let scoreRows = "";
      const maxLen = Math.max(judge.aff_scores.length, judge.neg_scores.length);
      for (let i = 0; i < maxLen; i++) {
        const label = scoreLabels[i] || `Criterion ${i + 1}`;
        const affVal = judge.aff_scores[i] || 0;
        const negVal = judge.neg_scores[i] || 0;
        const affPct = (affVal / 10) * 100;
        const negPct = (negVal / 10) * 100;
        const winner = affVal > negVal ? "aff-wins" : negVal > affVal ? "neg-wins" : "tie";
        scoreRows += `
          <div class="exp-score-row">
            <div class="exp-score-criterion">${label}</div>
            <div class="exp-score-dual">
              <div class="exp-score-bar-wrap aff-wrap">
                <div class="exp-score-bar-track">
                  <div class="exp-score-bar-fill aff-fill ${winner === 'aff-wins' ? 'winner' : ''}" style="width:${affPct}%"></div>
                </div>
                <span class="exp-score-val ${winner === 'aff-wins' ? 'winner-val' : ''}">${affVal}</span>
              </div>
              <div class="exp-score-bar-wrap neg-wrap">
                <div class="exp-score-bar-track">
                  <div class="exp-score-bar-fill neg-fill ${winner === 'neg-wins' ? 'winner' : ''}" style="width:${negPct}%"></div>
                </div>
                <span class="exp-score-val ${winner === 'neg-wins' ? 'winner-val' : ''}">${negVal}</span>
              </div>
            </div>
          </div>`;
      }
      scoreComparisonHtml = `
        <div class="exp-scores-card">
          <div class="exp-scores-header">
            <h4>Score Breakdown</h4>
            <div class="exp-scores-legend">
              <span class="legend-dot aff-dot"></span> Affirmative
              <span class="legend-dot neg-dot"></span> Negative
            </div>
          </div>
          ${scoreRows}
        </div>`;
    }

    container.innerHTML = `
      <div class="exp-detail-card">
        <div class="exp-config-strip exp-config-strip--${configColor}">
          <div class="exp-config-strip-left">
            <span class="exp-config-icon">${configIcon}</span>
            <div>
              <div class="exp-config-name">${exp.config_label}</div>
              <div class="exp-config-topic">${exp.topic}</div>
            </div>
          </div>
          <div class="exp-config-strip-right">
            <span class="exp-trial-chip">Trial ${exp.trial}</span>
          </div>
        </div>

        <div class="exp-narrative">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/></svg>
          <p>${narrative}</p>
        </div>

        <div class="exp-quick-stats">
          <div class="exp-qstat exp-qstat--verdict">
            <div class="exp-qstat-label">Winner</div>
            <div class="exp-qstat-value"><span class="verdict-badge ${verdictClass}">${verdictWinner}</span></div>
          </div>
          <div class="exp-qstat exp-qstat--words">
            <div class="exp-qstat-label">Avg Words</div>
            <div class="exp-qstat-value">${avgWords}</div>
          </div>
          <div class="exp-qstat exp-qstat--duration">
            <div class="exp-qstat-label">Duration</div>
            <div class="exp-qstat-value">${fmtTime(exp.wall_clock_seconds)}</div>
          </div>
          <div class="exp-qstat exp-qstat--speeches">
            <div class="exp-qstat-label">Speeches</div>
            <div class="exp-qstat-value">${exp.speeches.length}</div>
          </div>
          <div class="exp-qstat exp-qstat--repairs">
            <div class="exp-qstat-label">Repairs</div>
            <div class="exp-qstat-value">${repairedCount}</div>
          </div>
          <div class="exp-qstat exp-qstat--fixed">
            <div class="exp-qstat-label">Claims Fixed</div>
            <div class="exp-qstat-value">${contradictionDrop}</div>
          </div>
        </div>

        <div class="exp-body-grid">
          <div class="exp-info-panel">
            <div class="exp-panel-title">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/></svg>
              Metadata
            </div>
            <div class="exp-kv-list">
              <div class="exp-kv"><span>Topic</span><span>${exp.topic}</span></div>
              <div class="exp-kv"><span>Configuration</span><span>${exp.config_label}</span></div>
              <div class="exp-kv"><span>Agents</span><span>${exp.agents_count || 1}</span></div>
              <div class="exp-kv"><span>Rounds</span><span>${exp.rounds || "—"}</span></div>
              <div class="exp-kv"><span>Moderator</span><span class="${exp.enable_moderator ? 'val-enabled' : 'val-disabled'}">${exp.enable_moderator ? "✓ Enabled" : "✗ Disabled"}</span></div>
              <div class="exp-kv"><span>Total Words</span><span>${totalWords.toLocaleString()}</span></div>
            </div>
          </div>

          <div class="exp-info-panel">
            <div class="exp-panel-title">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22c5.523 0 10-4.477 10-10S17.523 2 12 2 2 6.477 2 12s4.477 10 10 10z"/><path d="m9 12 2 2 4-4"/></svg>
              Judge Verdict
            </div>
            <div class="exp-verdict-hero">
              <div class="exp-verdict-winner-big ${verdictClass}">${verdictWinner}</div>
              <div class="exp-verdict-margin">${judge.verdict_margin || "No margin data"}</div>
            </div>
            <div class="exp-verdict-totals">
              <div class="exp-verdict-side aff-total">
                <span class="exp-vs-label">AFF</span>
                <span class="exp-vs-value">${judge.aff_total || "—"}</span>
              </div>
              <span class="exp-vs-divider">vs</span>
              <div class="exp-verdict-side neg-total">
                <span class="exp-vs-label">NEG</span>
                <span class="exp-vs-value">${judge.neg_total || "—"}</span>
              </div>
            </div>
          </div>
        </div>

        ${scoreComparisonHtml}

        ${
          goldenSpeech
            ? `<div class="exp-golden-section">
                <div class="exp-golden-header" onclick="this.parentElement.classList.toggle('expanded')">
                  <div class="exp-golden-title">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
                    Golden Speech / Final Output
                  </div>
                  <button class="exp-golden-toggle">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
                  </button>
                </div>
                <div class="exp-golden-body">
                  <div class="golden-speech">${escapeHtml(goldenSpeech)}</div>
                </div>
              </div>`
            : ""
        }
      </div>
    `;
  }

  function escapeHtml(str) {
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // ─── TRANSCRIPTS ───
  function populateTranscriptSelector() {
    const select = $("#transcript-select");
    let firstValue = "";
    D.forEach((exp, i) => {
      if (!DISPLAY_CONFIG_ORDER.includes(exp.config_id)) return;
      const opt = document.createElement("option");
      opt.value = i;
      opt.textContent = `${exp.config_label} — Trial ${exp.trial}`;
      select.appendChild(opt);
      if (!firstValue && exp.config_id === "pair_mod") firstValue = String(i);
    });

    select.addEventListener("change", () => {
      const idx = parseInt(select.value);
      if (isNaN(idx)) {
        $("#transcript-view").innerHTML = "";
        return;
      }
      renderTranscript(D[idx]);
    });

    if (firstValue) {
      select.value = firstValue;
      renderTranscript(D[parseInt(firstValue, 10)]);
    }
  }

  function renderTranscript(exp) {
    const container = $("#transcript-view");
    container.innerHTML = "";
    const moderationBySpeechKey = new Map(
      (exp.moderation_events || []).map((evt) => [
        `${evt.agent}::${evt.side}::${evt.round}::${evt.turn}`,
        evt,
      ])
    );

    // Transcript summary header
    const totalWords = exp.speeches.reduce((a, s) => a + s.word_count, 0);
    const repairedCount = exp.speeches.filter((s) => s.was_regenerated).length;
    const cleanCount = exp.speeches.filter(s => !s.was_regenerated && s.initial_contradicted === 0).length;
    const configColor = exp.config_id === "zero_shot" ? "amber" : exp.config_id === "pair_unmod" ? "blue" : "emerald";
    const configIcon = exp.config_id === "zero_shot" ? "⚡" : exp.config_id === "pair_unmod" ? "⚔️" : "🛡️";

    const summaryBar = el("div", `transcript-summary-bar transcript-summary--${configColor}`);
    summaryBar.innerHTML = `
      <div class="ts-bar-left">
        <span class="ts-bar-icon">${configIcon}</span>
        <div>
          <div class="ts-bar-title">${exp.config_label} — Trial ${exp.trial}</div>
          <div class="ts-bar-subtitle">${exp.topic}</div>
        </div>
      </div>
      <div class="ts-bar-stats">
        <div class="ts-bar-stat"><span class="ts-stat-num">${exp.speeches.length}</span><span class="ts-stat-label">Speeches</span></div>
        <div class="ts-bar-stat"><span class="ts-stat-num">${totalWords.toLocaleString()}</span><span class="ts-stat-label">Words</span></div>
        <div class="ts-bar-stat"><span class="ts-stat-num">${cleanCount}</span><span class="ts-stat-label">Clean</span></div>
        <div class="ts-bar-stat"><span class="ts-stat-num">${repairedCount}</span><span class="ts-stat-label">Repaired</span></div>
      </div>
    `;
    container.appendChild(summaryBar);

    if (exp.speeches.length === 0) {
      container.innerHTML +=
        '<div class="empty-state"><div class="empty-state-icon">📝</div>No speeches recorded</div>';
      return;
    }

    // Timeline container
    const timeline = el("div", "transcript-timeline");

    exp.speeches.forEach((speech, idx) => {
      const moderationEvent = moderationBySpeechKey.get(
        `${speech.agent}::${speech.side}::${speech.round}::${speech.turn}`
      );
      const isAff = speech.side === "AFFIRMATIVE";
      const isNeg = speech.side === "NEGATIVE";
      const sideKey = isAff ? "aff" : isNeg ? "neg" : "neutral";

      const entry = el("div", `tl-entry tl-entry--${sideKey} animate-in`);
      entry.style.animationDelay = `${Math.min(idx * 0.05, 0.5)}s`;

      // Status badge
      let statusBadge = "";
      if (speech.was_regenerated) {
        statusBadge = '<span class="tl-status-badge tl-status--repaired">🔄 Repaired</span>';
      } else if (speech.initial_contradicted > 0) {
        statusBadge = `<span class="tl-status-badge tl-status--warning">⚠ ${speech.initial_contradicted}→${speech.final_contradicted} contradictions</span>`;
      } else {
        statusBadge = '<span class="tl-status-badge tl-status--clean">✓ Clean</span>';
      }

      // Moderation panel HTML
      const modHtml = renderTranscriptModerationPanel(speech, moderationEvent, exp.enable_moderator);

      const speechId = `speech-${idx}`;
      entry.innerHTML = `
        <div class="tl-marker">
          <div class="tl-dot tl-dot--${sideKey}"></div>
          <div class="tl-line"></div>
        </div>
        <div class="tl-content">
          <div class="tl-speech-card tl-speech--${sideKey}">
            <div class="tl-speech-head">
              <div class="tl-speech-head-left">
                <span class="tl-agent tl-agent--${sideKey}">${speech.agent}</span>
                <span class="tl-side-tag tl-side-tag--${sideKey}">${speech.side}</span>
              </div>
              <div class="tl-speech-head-right">
                <span class="tl-meta-chip">R${speech.round}</span>
                <span class="tl-meta-chip">T${speech.turn}</span>
                <span class="tl-meta-chip">${speech.word_count}w</span>
                ${statusBadge}
              </div>
            </div>
            <div class="tl-speech-body" id="${speechId}">
              <div class="tl-speech-text">${escapeHtml(speech.text)}</div>
            </div>
            <button class="tl-expand-btn" onclick="
              const body = document.getElementById('${speechId}');
              body.classList.toggle('expanded');
              this.textContent = body.classList.contains('expanded') ? '↑ Collapse' : '↓ Show Full Text';
            ">↓ Show Full Text</button>
          </div>
          <div class="tl-mod-panel tl-mod--${moderationEvent ? (moderationEvent.regeneration_triggered ? 'warn' : 'ok') : 'disabled'}">
            ${modHtml}
          </div>
        </div>
      `;

      timeline.appendChild(entry);
    });

    container.appendChild(timeline);
  }

  function renderTranscriptModerationPanel(speech, evt, moderatorEnabled) {
    if (!evt) {
      const icon = moderatorEnabled
        ? '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" opacity="0.4"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>'
        : '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" opacity="0.4"><path d="M17 10H3M21 6H3M21 14H3M17 18H3"/></svg>';
      return `
        <div class="tl-mod-header">
          ${icon}
          <span class="tl-mod-title">Moderator</span>
          <span class="moderation-status unavailable">${moderatorEnabled ? "Missing" : "N/A"}</span>
        </div>
        <div class="tl-mod-empty">
          ${moderatorEnabled
            ? "No moderator review recorded."
            : "Unmoderated — no repair data."}
        </div>
      `;
    }

    // Build claim breakdown bar
    const total = (evt.supported || 0) + (evt.contradicted || 0) + (evt.mixed || 0) + (evt.overstated || 0) + (evt.unverifiable || 0);
    let breakdownHtml = "";
    if (total > 0) {
      const segments = [];
      if (evt.supported > 0) segments.push(`<div class="cb-seg cb-seg--supported" style="width:${(evt.supported/total)*100}%" title="${evt.supported} Supported"></div>`);
      if (evt.contradicted > 0) segments.push(`<div class="cb-seg cb-seg--contradicted" style="width:${(evt.contradicted/total)*100}%" title="${evt.contradicted} Contradicted"></div>`);
      if (evt.mixed > 0) segments.push(`<div class="cb-seg cb-seg--mixed" style="width:${(evt.mixed/total)*100}%" title="${evt.mixed} Mixed"></div>`);
      if (evt.overstated > 0) segments.push(`<div class="cb-seg cb-seg--overstated" style="width:${(evt.overstated/total)*100}%" title="${evt.overstated} Overstated"></div>`);
      if (evt.unverifiable > 0) segments.push(`<div class="cb-seg cb-seg--unverifiable" style="width:${(evt.unverifiable/total)*100}%" title="${evt.unverifiable} Unverifiable"></div>`);
      breakdownHtml = `<div class="cb-bar">${segments.join("")}</div>`;
    }

    let pills = "";
    if (evt.supported > 0) pills += `<span class="mod-pill supported">✓ ${evt.supported}</span>`;
    if (evt.contradicted > 0) pills += `<span class="mod-pill contradicted">✗ ${evt.contradicted}</span>`;
    if (evt.mixed > 0) pills += `<span class="mod-pill mixed">◐ ${evt.mixed}</span>`;
    if (evt.overstated > 0) pills += `<span class="mod-pill overstated">↑ ${evt.overstated}</span>`;
    if (evt.unverifiable > 0) pills += `<span class="mod-pill unverifiable">? ${evt.unverifiable}</span>`;
    if (!pills) pills = `<span class="mod-pill neutral">No issues</span>`;

    const claimsHtml =
      evt.claim_details && evt.claim_details.length > 0
        ? `<div class="tl-claims-list">${evt.claim_details
            .map(
              (cd) => `
                <div class="tl-claim">
                  <span class="tl-claim-verdict tl-claim-verdict--${cd.verdict}">${cd.verdict === 'SUPPORTED' ? '✓' : cd.verdict === 'CONTRADICTED' ? '✗' : cd.verdict === 'MIXED' ? '◐' : cd.verdict === 'OVERSTATED' ? '↑' : '?'}</span>
                  <span class="tl-claim-text">${escapeHtml(cd.claim)}</span>
                </div>`
            )
            .join("")}</div>`
        : "";

    return `
      <div class="tl-mod-header">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
        <span class="tl-mod-title">Moderator</span>
        <span class="moderation-status ${evt.regeneration_triggered ? "warn" : "ok"}">
          ${evt.regeneration_triggered ? "⚠ Regenerated" : "✓ Accepted"}
        </span>
      </div>
      <div class="tl-mod-meta">
        <span>${evt.claims_checked} claims checked</span>
      </div>
      ${breakdownHtml}
      <div class="mod-summary">${pills}</div>
      ${claimsHtml}
    `;
  }

  // ─── SMOOTH NAV HIGHLIGHT ───
  function setupNavHighlight() {
    const sections = $$("section[id]");
    const navLinks = $$(".nav-links a");

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            navLinks.forEach((l) => {
              l.style.color =
                l.getAttribute("href") === `#${entry.target.id}`
                  ? "var(--accent)"
                  : "";
            });
          }
        });
      },
      { threshold: 0.3 }
    );

    sections.forEach((s) => observer.observe(s));
  }

  // ─── INIT ───
  renderHeroStats();
  renderOverview();
  renderPaperMetrics();
  renderComparison();
  renderExperimentSelector();
  renderExperimentDetail();
  populateTranscriptSelector();
  setupNavHighlight();
});
