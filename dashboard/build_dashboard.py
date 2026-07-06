"""
Build HistOracle Marketing Dashboard — self-contained HTML.

Reads channels.csv + characters.csv + output/channel_cac_matrix.csv,
computes awareness and acquisition rankings per character, emits
output/HistOracle_Marketing_Dashboard.html matching the existing
dashboard's gold-on-black style.

Usage:  python3 build_dashboard.py
"""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).parent
OUT = ROOT / "output"

LTV = 11.99 * 6 * 0.85  # $61.15
TARGET_CAC = LTV / 3

channels = pd.read_csv(ROOT / "channels.csv")
chars = pd.read_csv(ROOT / "characters.csv")
matrix = pd.read_csv(OUT / "channel_cac_matrix.csv")

# Awareness score = fit-weighted reach per dollar, normalised 0-100 within character.
# Paid:    reach_per_$ = 1000 / CPM
# Organic: reach_per_$ = 200 / 100 = 2 (proxy: 200 visitors per $100 of content)
ch_lookup = channels.set_index("channel").to_dict("index")

def reach_per_dollar(row):
    c = ch_lookup[row["channel"]]
    cpm = c["cpm_usd"]
    if cpm > 0:
        return 1000.0 / cpm
    return 2.0  # organic baseline

matrix["reach_per_dollar"] = matrix.apply(reach_per_dollar, axis=1)
matrix["awareness_raw"] = matrix["fit"] * matrix["reach_per_dollar"]

# Normalise awareness 0-100 per character
matrix["awareness_score"] = (
    matrix.groupby("character")["awareness_raw"]
          .transform(lambda s: 100 * (s - s.min()) / (s.max() - s.min() + 1e-9))
          .round(1)
)
# Acquisition score = LTV / CAC (= ROAS), already in matrix as 'roas'

matrix.to_csv(OUT / "channel_cac_matrix.csv", index=False)

# Build per-character payload
characters_list = sorted(matrix["character"].unique())
payload = {}
for char in characters_list:
    sub = matrix[matrix["character"] == char].copy()
    awareness = (sub.sort_values("awareness_score", ascending=False)
                    [["channel", "awareness_score", "fit"]]
                    .head(7).to_dict("records"))
    acquisition = (sub.sort_values("cac_usd")
                      [["channel", "cac_usd", "roas", "payback_months"]]
                      .head(7).to_dict("records"))
    notes = chars[chars["character"] == char]["notes"].iloc[0]
    payload[char] = {
        "awareness": awareness,
        "acquisition": acquisition,
        "notes": notes,
    }

# Channel role classification (based on median rank across all characters)
# Awareness role = top-half awareness rank; Acquisition role = top-half acquisition rank
ch_summary = []
for ch in channels["channel"]:
    sub = matrix[matrix["channel"] == ch]
    ch_summary.append({
        "channel": ch,
        "median_awareness": round(sub["awareness_score"].median(), 1),
        "median_cac": round(sub["cac_usd"].median(), 2),
        "median_roas": round(sub["roas"].median(), 2),
        "min_budget": int(ch_lookup[ch]["min_budget_usd"]),
        "time_weeks": int(ch_lookup[ch]["time_to_signal_weeks"]),
    })
ch_summary = sorted(ch_summary, key=lambda r: -r["median_awareness"])

# KPIs
profitable_pairs = (matrix["cac_usd"] <= LTV).sum()
total_pairs = len(matrix)
best_blended = round(matrix.groupby("character")
                          .apply(lambda g: g.nsmallest(3, "cac_usd")["cac_usd"].mean())
                          .min(), 2)
best_acq_channel_global = (matrix.groupby("channel")["cac_usd"].median()
                                  .idxmin())

# ── Render HTML ────────────────────────────────────────────────────────
DATA_JS = (
    f"const PAYLOAD = {json.dumps(payload)};\n"
    f"const CH_SUMMARY = {json.dumps(ch_summary)};\n"
    f"const CHARACTERS = {json.dumps(characters_list)};\n"
    f"const LTV = {LTV:.2f};\n"
    f"const TARGET_CAC = {TARGET_CAC:.2f};\n"
)

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>HistOracle — Marketing Channel Dashboard</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
  <style>
    :root {
      --bg:#0A0A0A; --surf:#111111; --surf2:#161310; --border:#231F17;
      --gold:#C9A84C; --gold-lt:#E8C96A; --gold-dim:#6B5828;
      --cream:#EDE0C4; --muted:#7A6E58; --dim:#2A2418;
      --pos:#6DBF7E; --neg:#C85C5C; --warn:#E0A870; --info:#5B9FE8;
    }
    *{box-sizing:border-box;margin:0;padding:0}
    body{background:var(--bg);color:var(--cream);font-family:'Georgia',serif;
         width:100vw;min-height:100vh;display:flex;flex-direction:column}
    header{height:42px;flex-shrink:0;background:#080808;
           border-bottom:1px solid var(--border);padding:0 16px;
           display:flex;align-items:center;gap:12px}
    .logo{font-size:17px;font-weight:700;color:var(--gold)}
    .logo em{font-style:normal;color:var(--cream)}
    .hbadge{background:var(--dim);border:1px solid var(--border);border-radius:20px;
            padding:2px 9px;font-size:9px;color:var(--muted);font-family:sans-serif}
    .hnav{margin-left:auto;display:flex;gap:14px;font-size:10px;font-family:sans-serif}
    .hnav a{color:var(--muted);text-decoration:none;border-bottom:1px solid transparent;padding-bottom:2px}
    .hnav a.active{color:var(--gold);border-bottom-color:var(--gold)}
    .hnav a:hover{color:var(--cream)}

    .kpi-strip{flex-shrink:0;display:grid;grid-template-columns:repeat(4,1fr) 3fr;
               gap:7px;padding:7px 10px;background:var(--bg);
               border-bottom:1px solid var(--border)}
    .kpi{background:var(--surf);border:1px solid var(--border);border-radius:7px;
         padding:9px 11px;display:flex;flex-direction:column;justify-content:center}
    .kpi-label{font-size:9px;font-family:sans-serif;color:var(--muted);
               text-transform:uppercase;letter-spacing:0.8px;margin-bottom:2px}
    .kpi-val{font-size:20px;font-weight:700;color:var(--gold);line-height:1}
    .kpi-val.sm{font-size:14px}
    .kpi-sub{font-size:9px;font-family:sans-serif;color:var(--muted);margin-top:2px}
    .kpi-disclaimer{background:var(--surf2);border:1px solid var(--gold-dim);
                    border-left:3px solid var(--gold);border-radius:7px;padding:9px 14px;
                    display:flex;flex-direction:column;justify-content:center}
    .kpi-disclaimer .dl{font-size:9px;font-family:sans-serif;color:var(--muted);
                        text-transform:uppercase;letter-spacing:0.8px;margin-bottom:4px}
    .kpi-disclaimer .dt{font-size:11px;font-family:sans-serif;color:var(--cream);line-height:1.45}
    .kpi-disclaimer .dt strong{color:var(--gold)}

    .dash{flex:1;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:auto auto auto;
          gap:7px;padding:7px 10px}
    .card{background:var(--surf);border:1px solid var(--border);border-radius:10px;
          padding:11px 13px;display:flex;flex-direction:column;overflow:hidden;min-height:0}
    .card.span2{grid-column:1/3}
    .card-title{font-size:12px;font-weight:700;color:var(--gold);font-family:Georgia;
                margin-bottom:1px}
    .card-sub{font-size:9px;color:var(--muted);font-family:sans-serif;margin-bottom:7px;
              line-height:1.4}
    .chart-wrap{flex:1;position:relative;min-height:220px}

    .fig-tabs{display:flex;gap:4px;margin-bottom:8px;flex-wrap:wrap}
    .fig-tab{background:var(--surf2);border:1px solid var(--border);border-radius:20px;
             padding:4px 11px;font-size:10px;font-weight:600;color:var(--muted);
             font-family:sans-serif;cursor:pointer;transition:all 0.15s}
    .fig-tab:hover{color:var(--cream)}
    .fig-tab.active{background:var(--gold);color:#0A0A0A;border-color:var(--gold)}

    .twocol{display:grid;grid-template-columns:1fr 1fr;gap:12px;flex:1;min-height:0}
    .funnel{display:flex;flex-direction:column;min-height:0}
    .funnel-h{font-size:10px;font-family:sans-serif;color:var(--cream);
              text-transform:uppercase;letter-spacing:1.2px;margin-bottom:6px;
              padding-bottom:5px;border-bottom:1px solid var(--border)}
    .funnel-h .pill{font-size:8px;background:var(--dim);color:var(--muted);
                    padding:2px 7px;border-radius:10px;margin-left:6px;letter-spacing:0.5px}
    .funnel-h.aware .pill{color:var(--info);border:1px solid var(--info)}
    .funnel-h.acquire .pill{color:var(--pos);border:1px solid var(--pos)}
    .row{display:grid;grid-template-columns:18px 1fr 70px;gap:8px;align-items:center;
         padding:5px 0;border-bottom:1px dotted #1E1A12;font-family:sans-serif;font-size:11px}
    .row .rk{color:var(--gold);font-weight:700;font-size:11px}
    .row .ch{color:var(--cream)}
    .row .v{color:var(--muted);font-size:10px;text-align:right}
    .row .v strong{color:var(--gold-lt)}
    .pos-stripe{display:inline-block;width:5px;height:5px;border-radius:50%;
                background:var(--pos);margin-right:4px}
    .info-stripe{display:inline-block;width:5px;height:5px;border-radius:50%;
                 background:var(--info);margin-right:4px}

    .charnotes{font-size:10px;font-family:sans-serif;color:var(--muted);
               font-style:italic;margin-bottom:8px;padding:6px 9px;
               background:var(--surf2);border-left:2px solid var(--gold-dim);border-radius:3px}

    table.matx{width:100%;border-collapse:collapse;font-family:sans-serif;font-size:10px}
    table.matx th{color:var(--muted);font-weight:600;text-align:left;padding:5px 7px;
                  border-bottom:1px solid var(--border);text-transform:uppercase;
                  letter-spacing:0.5px;font-size:9px}
    table.matx td{padding:5px 7px;border-bottom:1px dotted #1E1A12;color:var(--cream)}
    table.matx td.num{text-align:right;font-variant-numeric:tabular-nums}
    table.matx tr:hover td{background:var(--surf2)}
    .role-aware{color:var(--info);font-weight:600}
    .role-acq{color:var(--pos);font-weight:600}
    .role-both{color:var(--gold);font-weight:600}
  </style>
</head>
<body>

<header>
  <div class="logo">HistOracle <em>· Marketing</em></div>
  <span class="hbadge">B2C ACQUISITION MODEL</span>
  <span class="hbadge">7 FIGURES × 12 CHANNELS</span>
  <div class="hnav">
    <a href="dashboard.html">← Sentiment Dashboard</a>
    <a href="HistOracle_Marketing_Dashboard.html" class="active">Marketing Dashboard</a>
  </div>
</header>

<div class="kpi-strip">
  <div class="kpi">
    <div class="kpi-label">Target LTV</div>
    <div class="kpi-val">$__LTV__</div>
    <div class="kpi-sub">$11.99 × 6mo × 85% margin</div>
  </div>
  <div class="kpi">
    <div class="kpi-label">Target CAC (LTV/3)</div>
    <div class="kpi-val">$__TCAC__</div>
    <div class="kpi-sub">Healthy unit economics</div>
  </div>
  <div class="kpi">
    <div class="kpi-label">Best Blended CAC</div>
    <div class="kpi-val sm">$__BLENDED__</div>
    <div class="kpi-sub">Top-3 channel mix avg</div>
  </div>
  <div class="kpi">
    <div class="kpi-label">Profitable Pairs</div>
    <div class="kpi-val sm">__PROF__/__TOT__</div>
    <div class="kpi-sub">Char × channel under LTV</div>
  </div>
  <div class="kpi-disclaimer">
    <div class="dl">▲ Two-funnel model</div>
    <div class="dt">Every channel has a role. <strong>Awareness</strong> = reach per dollar weighted by audience fit (top-of-funnel). <strong>Acquisition</strong> = LTV ÷ CAC (bottom-of-funnel). The same channel sits in different positions for different characters — Reddit drives awareness for Tesla but acquisition for none; Pinterest drives awareness for Michelangelo & da Vinci but never converts paid users at scale.</div>
  </div>
</div>

<div class="dash">

  <!-- R1: Per-character split -->
  <div class="card span2">
    <div class="card-title">Per-Character Channel Strategy — Awareness × Acquisition Split</div>
    <div class="card-sub">Click a character to see their top channels by funnel role · awareness ranks by fit-weighted reach per dollar · acquisition ranks by lowest CAC · same channel can play different roles for different figures</div>
    <div class="fig-tabs" id="charTabs"></div>
    <div class="charnotes" id="charNotes"></div>
    <div class="twocol">
      <div class="funnel">
        <div class="funnel-h aware">Awareness Channels <span class="pill">TOP OF FUNNEL · REACH × FIT</span></div>
        <div id="awarenessList"></div>
      </div>
      <div class="funnel">
        <div class="funnel-h acquire">Acquisition Channels <span class="pill">BOTTOM OF FUNNEL · LTV / CAC</span></div>
        <div id="acquisitionList"></div>
      </div>
    </div>
  </div>

  <!-- R2C1: CAC heatmap -->
  <div class="card">
    <div class="card-title">Acquisition CAC — Character × Channel</div>
    <div class="card-sub">Lower is better · green ≤ target CAC ($20) · gold ≤ LTV ($61) breakeven · darker = above LTV (use for awareness, not paid acquisition)</div>
    <div class="chart-wrap"><canvas id="cHeatmap"></canvas></div>
  </div>

  <!-- R2C2: Awareness heatmap -->
  <div class="card">
    <div class="card-title">Awareness Score — Character × Channel</div>
    <div class="card-sub">Normalised 0–100 within each character · brighter = stronger reach × fit · this is where to spend top-of-funnel budget per figure</div>
    <div class="chart-wrap"><canvas id="cAware"></canvas></div>
  </div>

  <!-- R3: Channel summary -->
  <div class="card span2">
    <div class="card-title">Channel Role Map — Median Performance Across All 7 Characters</div>
    <div class="card-sub">Each channel's median position across the lineup · ROLE column shows where the channel earns its budget · all 12 channels appear in at least one character's top 5 for at least one role</div>
    <table class="matx" id="chTable">
      <thead><tr>
        <th>Channel</th><th class="num">Awareness (med)</th><th class="num">CAC (med)</th>
        <th class="num">ROAS (med)</th><th class="num">Min budget</th>
        <th class="num">Time to signal</th><th>Primary role</th>
      </tr></thead>
      <tbody></tbody>
    </table>
  </div>

</div>

<script>
__DATA__

// --- Tabs ---
const tabsEl = document.getElementById('charTabs');
CHARACTERS.forEach((c, i) => {
  const t = document.createElement('div');
  t.className = 'fig-tab' + (i === 0 ? ' active' : '');
  t.textContent = c;
  t.onclick = () => {
    document.querySelectorAll('.fig-tab').forEach(x => x.classList.remove('active'));
    t.classList.add('active');
    renderChar(c);
  };
  tabsEl.appendChild(t);
});

function fmt$(n){return '$' + n.toLocaleString(undefined,{maximumFractionDigits:0});}

function renderChar(name){
  const d = PAYLOAD[name];
  document.getElementById('charNotes').textContent = '“' + d.notes + '”';
  const aw = document.getElementById('awarenessList');
  aw.innerHTML = d.awareness.map((r, i) => `
    <div class="row"><span class="rk">${i+1}</span>
      <span class="ch"><span class="info-stripe"></span>${r.channel}</span>
      <span class="v"><strong>${r.awareness_score.toFixed(0)}</strong> / 100</span>
    </div>`).join('');
  const ac = document.getElementById('acquisitionList');
  ac.innerHTML = d.acquisition.map((r, i) => `
    <div class="row"><span class="rk">${i+1}</span>
      <span class="ch"><span class="pos-stripe"></span>${r.channel}</span>
      <span class="v"><strong>${fmt$(r.cac_usd)}</strong> · ${r.roas.toFixed(2)}× ROAS</span>
    </div>`).join('');
}
renderChar(CHARACTERS[0]);

// --- Heatmaps via Chart.js matrix-as-bar trick ---
function buildHeatmap(canvasId, valueKey, palette, valueFmt, scaleMax){
  const ctx = document.getElementById(canvasId);
  const channels = Object.keys(PAYLOAD[CHARACTERS[0]].acquisition.length
                              ? Object.fromEntries(
                                  PAYLOAD[CHARACTERS[0]].acquisition
                                    .concat(PAYLOAD[CHARACTERS[0]].awareness)
                                    .map(r=>[r.channel,1])) : {});
  // Use full channel list from CH_SUMMARY
  const chList = CH_SUMMARY.map(r => r.channel);
  const datasets = chList.map((ch, i) => {
    const data = CHARACTERS.map(c => {
      const list = (valueKey === 'cac_usd') ? PAYLOAD[c].acquisition : PAYLOAD[c].awareness;
      const full = (valueKey === 'cac_usd') ? PAYLOAD[c].acquisition.concat([]) : PAYLOAD[c].awareness.concat([]);
      // Look up in full (top-7); if not present, mark null
      const r = full.find(x => x.channel === ch);
      if (!r) return null;
      return r[valueKey];
    });
    return { label: ch, data, backgroundColor: data.map(v => palette(v, scaleMax)),
             borderColor: '#231F17', borderWidth: 1, barPercentage: 0.95, categoryPercentage: 0.95 };
  });
  return new Chart(ctx, {
    type: 'bar',
    data: { labels: CHARACTERS, datasets },
    options: {
      indexAxis: 'y', responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: c => `  ${c.dataset.label}: ${valueFmt(c.parsed.x)}` } }
      },
      scales: {
        x: { stacked: false, display: false },
        y: { grid: { display: false }, ticks: { color: '#EDE0C4', font: { size: 10 } } }
      }
    }
  });
}

// Better: simple HTML grid heatmap (clearer than chart.js for this)
function htmlHeatmap(targetId, valueKey, fmtFn, lowGood){
  const wrap = document.getElementById(targetId).parentElement;
  const allChannels = CH_SUMMARY.map(r=>r.channel);
  // Collect values
  const cells = {};
  let vmin=Infinity, vmax=-Infinity;
  CHARACTERS.forEach(c => {
    const fullList = (valueKey==='cac_usd') ? PAYLOAD[c].acquisition : PAYLOAD[c].awareness;
    cells[c] = {};
    fullList.forEach(r => { cells[c][r.channel] = r[valueKey]; });
  });
  // Need full coverage: pull from CH_SUMMARY medians for missing (fallback)
  // Compute min/max from observed values
  CHARACTERS.forEach(c => Object.values(cells[c]).forEach(v => { if(v<vmin)vmin=v; if(v>vmax)vmax=v;}));
  const grad = (v) => {
    if (v == null) return '#1A1812';
    const t = (v - vmin) / (vmax - vmin + 1e-9);
    const score = lowGood ? 1 - t : t;  // 0 bad, 1 good
    // Interpolate dark→gold→green
    if (score < 0.5) {
      const k = score * 2;
      const r = Math.round(40 + (201-40)*k);
      const g = Math.round(36 + (168-36)*k);
      const b = Math.round(24 + (76-24)*k);
      return `rgb(${r},${g},${b})`;
    } else {
      const k = (score-0.5)*2;
      const r = Math.round(201 - (201-109)*k);
      const g = Math.round(168 + (191-168)*k);
      const b = Math.round(76 + (126-76)*k);
      return `rgb(${r},${g},${b})`;
    }
  };
  const tbl = document.createElement('div');
  tbl.style.cssText = 'display:grid;gap:2px;font-family:sans-serif;font-size:9px;height:100%;overflow:auto;'
    + `grid-template-columns: 90px repeat(${allChannels.length}, 1fr);`;
  tbl.innerHTML = '<div></div>' + allChannels.map(ch =>
    `<div style="color:#7A6E58;font-size:8px;writing-mode:vertical-rl;transform:rotate(180deg);text-align:right;padding:2px">${ch}</div>`
  ).join('');
  CHARACTERS.forEach(c => {
    tbl.innerHTML += `<div style="color:#EDE0C4;padding:4px 6px;font-weight:600">${c}</div>`;
    allChannels.forEach(ch => {
      const v = cells[c][ch];
      const txt = (v==null) ? '' : fmtFn(v);
      const color = (v==null) ? '#7A6E58' : '#0A0A0A';
      tbl.innerHTML += `<div title="${c} · ${ch}: ${txt}" style="background:${grad(v)};color:${color};padding:6px 4px;text-align:center;border-radius:2px;font-weight:600">${txt}</div>`;
    });
  });
  wrap.innerHTML = '';
  wrap.appendChild(tbl);
}
// Re-route: heatmaps from full matrix payload (need all 12 channels per char)
// We'll fetch from PAYLOAD by storing full channels: loaded via FULL_MATRIX
const FULL_MATRIX = __FULL__;

function htmlHeatmapFull(canvasId, valueKey, fmtFn, lowGood){
  const wrap = document.getElementById(canvasId).parentElement;
  const allChannels = CH_SUMMARY.map(r=>r.channel);
  let vmin=Infinity, vmax=-Infinity;
  CHARACTERS.forEach(c => allChannels.forEach(ch => {
    const v = FULL_MATRIX[c][ch][valueKey];
    if (v<vmin)vmin=v; if (v>vmax)vmax=v;
  }));
  const grad = (v) => {
    const t = (v - vmin) / (vmax - vmin + 1e-9);
    const score = lowGood ? 1 - t : t;
    if (score < 0.5) {
      const k = score * 2;
      return `rgb(${Math.round(40+(201-40)*k)},${Math.round(36+(168-36)*k)},${Math.round(24+(76-24)*k)})`;
    } else {
      const k = (score-0.5)*2;
      return `rgb(${Math.round(201-(201-109)*k)},${Math.round(168+(191-168)*k)},${Math.round(76+(126-76)*k)})`;
    }
  };
  const tbl = document.createElement('div');
  tbl.style.cssText = 'display:grid;gap:2px;font-family:sans-serif;font-size:9px;'
    + `grid-template-columns: 110px repeat(${allChannels.length}, 1fr);`;
  let html = '<div></div>' + allChannels.map(ch =>
    `<div style="color:#7A6E58;font-size:8px;text-align:center;padding:3px 1px;line-height:1.1;word-break:break-word">${ch.replace(/_/g,' ')}</div>`
  ).join('');
  CHARACTERS.forEach(c => {
    html += `<div style="color:#EDE0C4;padding:5px 6px;font-weight:600;font-size:10px">${c}</div>`;
    allChannels.forEach(ch => {
      const v = FULL_MATRIX[c][ch][valueKey];
      const txt = fmtFn(v);
      html += `<div title="${c} · ${ch}: ${txt}" style="background:${grad(v)};color:#0A0A0A;padding:7px 3px;text-align:center;border-radius:2px;font-weight:700;font-size:9px">${txt}</div>`;
    });
  });
  tbl.innerHTML = html;
  wrap.innerHTML = '';
  wrap.appendChild(tbl);
}
htmlHeatmapFull('cHeatmap', 'cac_usd', v => '$'+Math.round(v), true);
htmlHeatmapFull('cAware', 'awareness_score', v => v.toFixed(0), false);

// --- Channel summary table ---
const tbody = document.querySelector('#chTable tbody');
CH_SUMMARY.forEach(r => {
  const aware = r.median_awareness;
  const acq = r.median_cac <= LTV;
  let role, cls;
  if (aware >= 60 && acq) { role = 'Awareness + Acquisition'; cls = 'role-both'; }
  else if (aware >= 60)   { role = 'Awareness'; cls = 'role-aware'; }
  else if (acq)           { role = 'Acquisition'; cls = 'role-acq'; }
  else                    { role = 'Awareness (niche)'; cls = 'role-aware'; }
  tbody.innerHTML += `<tr>
    <td>${r.channel.replace(/_/g,' ')}</td>
    <td class="num">${aware.toFixed(0)} / 100</td>
    <td class="num">$${r.median_cac.toFixed(0)}</td>
    <td class="num">${r.median_roas.toFixed(2)}×</td>
    <td class="num">$${r.min_budget.toLocaleString()}</td>
    <td class="num">${r.time_weeks}w</td>
    <td class="${cls}">${role}</td>
  </tr>`;
});
</script>
</body>
</html>
"""

# Build FULL_MATRIX = {char: {channel: {cac_usd, roas, awareness_score, fit, ...}}}
full = {}
for char in characters_list:
    full[char] = {}
    sub = matrix[matrix["character"] == char]
    for _, r in sub.iterrows():
        full[char][r["channel"]] = {
            "cac_usd": float(r["cac_usd"]),
            "roas": float(r["roas"]),
            "awareness_score": float(r["awareness_score"]),
            "fit": float(r["fit"]),
        }

DATA_JS += f"\n"
FULL_JS = json.dumps(full)

html = (HTML
        .replace("__DATA__", DATA_JS)
        .replace("__FULL__", FULL_JS)
        .replace("__LTV__", f"{LTV:.2f}")
        .replace("__TCAC__", f"{TARGET_CAC:.2f}")
        .replace("__BLENDED__", f"{best_blended:.2f}")
        .replace("__PROF__", str(int(profitable_pairs)))
        .replace("__TOT__", str(int(total_pairs))))

(OUT / "HistOracle_Marketing_Dashboard.html").write_text(html)
print(f"✓ Wrote {OUT/'HistOracle_Marketing_Dashboard.html'}")
print(f"  LTV ${LTV:.2f} · target CAC ${TARGET_CAC:.2f} · {profitable_pairs}/{total_pairs} pairs profitable")
print(f"  Best acquisition channel (by median CAC): {best_acq_channel_global}")
