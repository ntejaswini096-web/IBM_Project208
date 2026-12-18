"""
Generates a 3-panel self-contained HTML report.
Left nav (20%) | Centre content (60%) | Right controls (20%)
St. Aloysius University gradient theme.
"""

import json, base64, csv

with open("results/summary.json") as f:
    s = json.load(f)

with open("results/charts_b64.json") as f:
    b64 = json.load(f)

def img(key):
    return "data:image/png;base64," + b64[key]

# ── Dataset preview ───────────────────────────────────────────────────────────
with open("Unemployment in India.csv", encoding="utf-8-sig") as f:
    reader = csv.reader(f)
    raw_headers = next(reader)
    all_preview_rows = [row for row in reader if any(c.strip() for c in row)]

clean_headers = [h.strip() for h in raw_headers]

# Column type classification
# unique  → Date-like / identifier columns (purple)
# numerical → numeric measurement columns (blue)
# categorical → text/category columns (green)
col_types = {
    "Region":                                     "categorical",
    "Date":                                        "unique",
    "Frequency":                                   "categorical",
    "Estimated Unemployment Rate (%)":             "numerical",
    "Estimated Employed":                          "numerical",
    "Estimated Labour Participation Rate (%)":     "numerical",
    "Area":                                        "categorical",
}

# Column one-line descriptions
col_descriptions = {
    "Region":                                     "Name of the Indian state or Union Territory.",
    "Date":                                        "Month-end date of the observation (monthly frequency).",
    "Frequency":                                   "Measurement frequency — all records are Monthly.",
    "Estimated Unemployment Rate (%)":             "Percentage of the labour force that is unemployed but actively seeking work.",
    "Estimated Employed":                          "Estimated number of employed individuals in that region for the month.",
    "Estimated Labour Participation Rate (%)":     "Percentage of the working-age population actively participating in the labour force.",
    "Area":                                        "Geographic classification of the observation — Rural or Urban.",
}

type_class = {"unique": "col-unique", "numerical": "col-numerical", "categorical": "col-categorical"}

preview_header_html = "".join(
    f'<th class="{type_class.get(col_types.get(h, "categorical"), "col-categorical")}">{h}</th>'
    for h in clean_headers
)
preview_body_html = ""
for i, row in enumerate(all_preview_rows):
    cls = ' class="alt"' if i % 2 == 1 else ""
    cells = "".join(
        f'<td class="{type_class.get(col_types.get(clean_headers[ci], "categorical"), "col-categorical")}-cell">{c.strip()}</td>'
        for ci, c in enumerate(row)
    )
    preview_body_html += f"<tr{cls}>{cells}</tr>"

# Column legend + descriptions HTML
col_legend_html = "".join(
    f"""<div class="col-desc-row">
      <span class="col-badge {type_class.get(col_types.get(h,'categorical'),'col-categorical')}-badge">{h}</span>
      <span class="col-desc-text">{col_descriptions.get(h, '')}</span>
    </div>"""
    for h in clean_headers
)

# ── Cleaning steps HTML ───────────────────────────────────────────────────────
cleaning_steps_html = "".join(
    f"""<div class="step-card">
    <div class="step-num">{i+1}</div>
    <div>
      <div class="step-title">{st["step"]}</div>
      <div class="step-action">{st["action"]}</div>
      <div class="before-after">
        <div class="ba-box ba-before"><div class="ba-label">Before</div>{st["before"]}</div>
        <div class="ba-box ba-after"><div class="ba-label">After</div>{st["after"]}</div>
      </div>
    </div>
  </div>"""
    for i, st in enumerate(s["cleaning_audit"]["steps"])
)

# ── Stats table rows ──────────────────────────────────────────────────────────
stats = s["descriptive_stats"]["Unemployment_Rate"]
stats_rows = "".join(f"""
  <tr><td>{label}</td><td class="num">{val}{'%' if label != 'Count' else ''}</td></tr>"""
  for label, val in [
      ("Count", int(stats["count"])),
      ("Mean", stats["mean"]),
      ("Std Dev", stats["std"]),
      ("Minimum", stats["min"]),
      ("Q1 (25th %ile)", stats["25%"]),
      ("Median", stats["50%"]),
      ("Q3 (75th %ile)", stats["75%"]),
      ("Maximum", stats["max"]),
  ]
)

top10_rows = "".join(
    f'<tr><td>{k}</td><td class="num red">{v}%</td></tr>'
    for k, v in s["top10_regions"].items()
)
bottom5_rows = "".join(
    f'<tr><td>{k}</td><td class="num green">{v}%</td></tr>'
    for k, v in s["bottom5_regions"].items()
)

# ── Distribution section HTML (pre-built to avoid nested f-strings) ──────────
def _shape_class(shape):
    if "Right" in shape: return "shape-right", "&#8599; " + shape
    if "Left"  in shape: return "shape-left",  "&#8600; " + shape
    return "shape-normal", "&#10003; " + shape

_num_col_meta = [
    ("Unemployment_Rate",         "Estimated Unemployment Rate (%)",        "numerical"),
    ("Employed",                  "Estimated Employed",                      "numerical"),
    ("Labour_Participation_Rate", "Estimated Labour Participation Rate (%)", "numerical"),
]
_cat_col_meta = [
    ("Region",    "Region",    "categorical"),
    ("Frequency", "Frequency", "categorical"),
    ("Area",      "Area",      "categorical"),
]

_dist_blocks = []

# Numerical columns
for col_key, col_label, col_type in _num_col_meta:
    ds = s["distribution_stats"][col_key]
    sc, shape_text = _shape_class(ds["shape"])
    slug = col_key.lower().replace("_", "")
    # format numbers nicely (use M suffix for Employed)
    def _fmt(v, key=col_key):
        if key == "Employed":
            return f"{v/1_000_000:.2f}M"
        return f"{v:.2f}"
    skew_cls    = "skew-warn"    if abs(ds["skew"]) > 1 else ""
    outlier_cls = "outlier-warn" if ds["outliers"] > 20   else ""
    _dist_blocks.append(f"""
<div class="dist-col-block">
  <div class="dist-col-header">
    <span class="dist-type-badge dist-type-{col_type}">{col_type.capitalize()}</span>
    <span class="dist-col-title">{col_label}</span>
  </div>
  <div class="dist-stat-row">
    <div class="dstat"><div class="ds-val">{_fmt(ds["mean"])}</div><div class="ds-lbl">Mean</div></div>
    <div class="dstat"><div class="ds-val">{_fmt(ds["median"])}</div><div class="ds-lbl">Median</div></div>
    <div class="dstat"><div class="ds-val">{_fmt(ds["std"])}</div><div class="ds-lbl">Std Dev</div></div>
    <div class="dstat {skew_cls}"><div class="ds-val">{ds["skew"]:.3f}</div><div class="ds-lbl">Skewness</div></div>
    <div class="dstat {outlier_cls}"><div class="ds-val">{ds["outliers"]}</div><div class="ds-lbl">Outliers (IQR)</div></div>
  </div>
  <span class="shape-tag {sc}">{shape_text}</span>
  <div class="dist-chart-wrap">
    <img src="{img(f'charts/dist_{slug}.png')}" alt="Distribution {col_label}">
  </div>
</div>
<hr class="dist-divider">""")

# Categorical columns
for col_key, col_label, col_type in _cat_col_meta:
    slug = col_key.lower()
    vc = s["cat_value_counts"][col_key]
    unique_count = len(vc)
    pills = "".join(
        f'<span class="cat-vc-pill"><b>{k}</b>: {v}</span>'
        for k, v in sorted(vc.items(), key=lambda x: -x[1])[:8]
    )
    _dist_blocks.append(f"""
<div class="dist-col-block">
  <div class="dist-col-header">
    <span class="dist-type-badge dist-type-{col_type}">{col_type.capitalize()}</span>
    <span class="dist-col-title">{col_label}</span>
  </div>
  <div class="dist-stat-row" style="grid-template-columns:repeat(2,auto) 1fr;">
    <div class="dstat"><div class="ds-val">{unique_count}</div><div class="ds-lbl">Unique Values</div></div>
    <div class="dstat"><div class="ds-val">{max(vc.values())}</div><div class="ds-lbl">Max Count</div></div>
  </div>
  <div class="cat-vc-row">{pills}</div>
  <div class="dist-chart-wrap">
    <img src="{img(f'charts/dist_{slug}.png')}" alt="Value Counts {col_label}">
  </div>
</div>
<hr class="dist-divider">""")

distribution_section_html = "\n".join(_dist_blocks).rstrip('<hr class="dist-divider">')

# ── Correlation section HTML (pre-built) ─────────────────────────────────────
_corr   = s["correlation"]
_matrix = _corr["matrix"]
_cols   = ["Unemployment_Rate", "Employed", "Labour_Participation_Rate"]
_col_labels = {
    "Unemployment_Rate":         "Unemployment Rate (%)",
    "Employed":                  "Estimated Employed",
    "Labour_Participation_Rate": "Labour Participation Rate (%)",
}
_col_short = {
    "Unemployment_Rate":         "UR (%)",
    "Employed":                  "Employed",
    "Labour_Participation_Rate": "LPR (%)",
}

def _cell_class(r, is_diag=False):
    if is_diag: return "cv-diag"
    if   r >= 0.90: return "cv-vhigh"
    elif r >= 0.70: return "cv-high"
    elif r >= 0.50: return "cv-mod"
    elif r >= 0.30: return "cv-weak"
    elif r <= -0.90: return "cv-neg-vhigh"
    elif r <= -0.70: return "cv-neg-high"
    elif r <= -0.50: return "cv-neg-mod"
    elif r <= -0.30: return "cv-neg-weak"
    else:            return "cv-negl"

def _r_cls(r):
    if   r >=  0.10: return "r-pos"
    elif r <= -0.10: return "r-neg"
    else:            return "r-negl"

# Build matrix table HTML
_hdr = "".join(f"<th>{_col_short[c]}</th>" for c in _cols)
_rows_html = ""
for row in _cols:
    _cells = ""
    for col in _cols:
        r   = _matrix[row][col]
        cls = _cell_class(r, is_diag=(row == col))
        _cells += f'<td class="{cls}">{r:.3f}</td>'
    _rows_html += f'<tr><td class="row-label">{_col_labels[row]}</td>{_cells}</tr>'

corr_matrix_html = f"""<div class="corr-matrix-wrap">
<table class="corr-tbl">
  <thead><tr><th class="row-head">Column</th>{_hdr}</tr></thead>
  <tbody>{_rows_html}</tbody>
</table>
</div>"""

# Pair insight texts (data-driven)
_pair_insights = {
    "Unemployment_Rate__Labour_Participation_Rate":
        "Higher unemployment does not linearly reduce labour participation in this dataset — both rural and urban areas show near-identical scatter, suggesting participation is structurally stable regardless of unemployment spikes.",
    "Unemployment_Rate__Employed":
        "A mild negative link: states with more employed workers tend to show slightly lower unemployment rates. Outliers (COVID spike months) drive some high-UR, low-employed clusters in the upper-left.",
    "Labour_Participation_Rate__Employed":
        "Near-zero relationship — the number of employed people is primarily driven by the region's population size, not by the overall participation rate.",
}

# Build pair cards
_pair_items = []
for pair_key, pd_ in _corr["pairs"].items():
    a, b = pair_key.split("__")
    r    = pd_["r"]
    _pair_items.append(f"""<div class="pair-card">
  <div class="pair-cols">{_col_labels[a]}<br>&#8597; {_col_labels[b]}</div>
  <div class="pair-r {_r_cls(r)}">{r:+.3f}</div>
  <div class="pair-interp">{pd_["interpretation"]}</div>
  <div class="pair-insight">{_pair_insights.get(pair_key, '')}</div>
</div>""")

corr_pairs_html = '<div class="pair-grid">' + "\n".join(_pair_items) + '</div>'

# Build scatter images row
_scatters = [
    ("Unemployment_Rate__Labour_Participation_Rate", "UR (%) vs LPR (%)"),
    ("Unemployment_Rate__Employed",                  "UR (%) vs Employed"),
    ("Labour_Participation_Rate__Employed",           "LPR (%) vs Employed"),
]
_scatter_imgs = "".join(
    f'<div class="scatter-wrap"><img src="{img(_corr["pairs"][k]["scatter_key"])}" alt="{lbl}"></div>'
    for k, lbl in _scatters
)

# ══════════════════════════════════════════════════════════════════════════════
html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Unemployment in India — Analysis Report</title>
<style>
/* ── Palette: St. Aloysius University ──────────────────────────────────────
   Navy       #0a1f5c   Blue  #1a3a8f
   Gold       #c9a84c   LtGold #f0d080
*/
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0;}}

html,body{{height:100%;overflow:hidden;
  font-family:-apple-system,"Segoe UI",system-ui,sans-serif;
  font-size:14px;line-height:1.6;color:#1f2328;
  background:linear-gradient(145deg,#0a1f5c 0%,#1a3a8f 45%,#c9a84c 100%);
  background-attachment:fixed;}}

/* ── App shell: top bar + 3 columns ───────────────────────────────────────── */
.topbar{{
  height:64px;min-height:64px;
  background:linear-gradient(90deg,#0a1f5c 0%,#1a3a8f 70%,#2a52b0 100%);
  border-bottom:3px solid #c9a84c;
  display:flex;align-items:center;padding:0 24px;gap:16px;
}}
.topbar h1{{font-size:20px;font-weight:700;color:#f0d080;white-space:nowrap;}}
.topbar .meta{{font-size:12px;color:#c9c9e0;margin-left:12px;}}

.shell{{display:flex;height:calc(100vh - 64px);overflow:hidden;}}

/* ── Left nav (20%) ──────────────────────────────────────────────────────── */
.lnav{{
  width:20%;min-width:170px;
  background:linear-gradient(180deg,#0a1f5c 0%,#122a70 100%);
  border-right:2px solid rgba(201,168,76,.4);
  overflow-y:auto;padding:16px 0;
  display:flex;flex-direction:column;gap:4px;
}}
.lnav .nav-section{{
  font-size:10px;font-weight:700;letter-spacing:.1em;
  color:#c9a84c;text-transform:uppercase;
  padding:14px 16px 4px;
}}
.lnav .nav-item{{
  display:flex;align-items:center;gap:10px;
  padding:9px 16px;cursor:pointer;
  font-size:13px;color:#c9c9e0;
  border-left:3px solid transparent;
  transition:background .15s,border-color .15s,color .15s;
  user-select:none;
}}
.lnav .nav-item:hover{{background:rgba(201,168,76,.12);color:#f0d080;}}
.lnav .nav-item.active{{
  background:rgba(201,168,76,.2);
  border-left-color:#c9a84c;color:#f0d080;font-weight:600;
}}
.nav-icon{{font-size:16px;width:20px;text-align:center;flex-shrink:0;}}

/* ── Centre content (60%) ────────────────────────────────────────────────── */
.content{{
  flex:1;overflow-y:auto;padding:24px 28px;
  background:rgba(255,255,255,.06);
}}
.section{{display:none;animation:fadeIn .2s ease;}}
.section.active{{display:block;}}
@keyframes fadeIn{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}

/* cards & panels */
.card{{
  background:#fff;border:1px solid #d4c090;border-radius:10px;
  padding:20px 24px;margin-bottom:20px;
}}
.card h2{{
  font-size:16px;font-weight:700;color:#0a1f5c;
  border-left:4px solid #c9a84c;padding-left:10px;
  margin:0 0 14px;
}}
.card h3{{font-size:14px;font-weight:600;color:#1a3a8f;margin:0 0 10px;}}

/* KPI grid */
.kpi-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:20px;}}
.kpi{{
  background:linear-gradient(160deg,#fff 55%,#f5edd8 100%);
  border:1px solid #c9a84c;border-radius:8px;padding:14px 16px;
}}
.kpi .lbl{{font-size:11px;color:#57606a;text-transform:uppercase;letter-spacing:.05em;}}
.kpi .val{{font-size:26px;font-weight:700;color:#1a3a8f;margin-top:2px;}}
.kpi .sub{{font-size:11px;color:#57606a;}}
.kpi.red .val{{color:#c0392b;}}
.kpi.gold .val{{color:#c9a84c;}}

/* COVID box */
.covid-box{{
  background:linear-gradient(135deg,#fff8f8,#fff3e0);
  border:1px solid #f5c6a0;border-radius:10px;
  padding:18px 22px;margin-bottom:20px;
}}
.covid-box h2{{border-left-color:#c0392b;}}
.covid-row{{display:flex;gap:16px;margin-top:12px;}}
.cstat{{
  flex:1;background:#fff;border:1px solid #f5c6a0;
  border-radius:7px;padding:12px;text-align:center;
}}
.cstat .cl{{font-size:11px;color:#57606a;}}
.cstat .cv{{font-size:22px;font-weight:700;margin-top:4px;}}
.cv.pre{{color:#1a3a8f;}} .cv.post{{color:#c0392b;}} .cv.chg{{color:#c9a84c;}}

/* Dataset table */
.table-wrap{{
  /* 7 rows × ~34px row height + ~37px header = ~275px */
  max-height:275px;overflow-y:auto;
  border:1px solid #c9a84c;border-radius:6px;
}}
.data-tbl{{width:100%;border-collapse:collapse;font-size:12.5px;white-space:nowrap;}}
.data-tbl thead tr{{position:sticky;top:0;z-index:1;}}
.data-tbl thead th{{
  font-weight:700;padding:9px 12px;text-align:left;
  border-right:1px solid rgba(255,255,255,.18);
}}
.data-tbl thead th:last-child{{border-right:none;}}
/* Column-type header colours */
.data-tbl thead th.col-unique{{background:#5b2d8e;color:#e8d5ff;}}
.data-tbl thead th.col-numerical{{background:#1a3a8f;color:#cce0ff;}}
.data-tbl thead th.col-categorical{{background:#0f6648;color:#c8f5e3;}}
/* Column-type cell colours (subtle tint) */
.data-tbl tbody td{{padding:7px 12px;border-bottom:1px solid #f0ecd8;border-right:1px solid #f0ecd8;}}
.data-tbl tbody td:last-child{{border-right:none;}}
.data-tbl tbody tr.alt td{{background:#fafafa;}}
.data-tbl tbody tr:last-child td{{border-bottom:none;}}
.col-unique-cell{{color:#5b2d8e;font-weight:500;}}
.col-numerical-cell{{color:#1a3a8f;font-weight:500;}}
.col-categorical-cell{{color:#0f5c3a;}}
/* Column legend + descriptions */
.col-legend{{margin-top:18px;}}
.col-legend-title{{font-size:11px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.06em;margin-bottom:10px;}}
.col-type-chips{{display:flex;gap:12px;margin-bottom:14px;flex-wrap:wrap;}}
.chip{{display:inline-flex;align-items:center;gap:5px;padding:3px 10px;border-radius:12px;font-size:11px;font-weight:600;}}
.chip-unique{{background:#ede0ff;color:#5b2d8e;border:1px solid #c5a5f0;}}
.chip-numerical{{background:#dce8ff;color:#1a3a8f;border:1px solid #90b4f0;}}
.chip-categorical{{background:#d4f5e8;color:#0f6648;border:1px solid #80d4b0;}}
.col-desc-row{{display:flex;align-items:baseline;gap:10px;padding:5px 0;border-bottom:1px solid #f0ecd8;font-size:12.5px;}}
.col-desc-row:last-child{{border-bottom:none;}}
.col-badge{{display:inline-block;padding:2px 9px;border-radius:10px;font-size:11px;font-weight:600;white-space:nowrap;flex-shrink:0;}}
.col-unique-badge{{background:#ede0ff;color:#5b2d8e;border:1px solid #c5a5f0;}}
.col-numerical-badge{{background:#dce8ff;color:#1a3a8f;border:1px solid #90b4f0;}}
.col-categorical-badge{{background:#d4f5e8;color:#0f6648;border:1px solid #80d4b0;}}
.col-desc-text{{color:#57606a;line-height:1.5;}}

/* General tables */
table.gen{{width:100%;border-collapse:collapse;font-size:13px;}}
table.gen th{{
  background:linear-gradient(90deg,#0a1f5c,#1a3a8f);color:#f0d080;
  font-weight:600;text-align:left;padding:8px 12px;border-bottom:2px solid #c9a84c;
}}
table.gen td{{padding:7px 12px;border-bottom:1px solid #f0ecd8;}}
table.gen tr:last-child td{{border-bottom:none;}}
td.num{{text-align:right;font-weight:600;}}
td.num.red{{color:#c0392b;}}
td.num.green{{color:#1a7a4a;}}
.two-col{{display:grid;grid-template-columns:1fr 1fr;gap:16px;}}

/* Charts */
.chart-img{{width:100%;border-radius:6px;display:block;}}
.chart-grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:20px;}}
.chart-grid .wide{{grid-column:1/-1;}}

/* Insight pills */
.insight{{
  background:linear-gradient(90deg,#eef1fb,#fdf8ec);
  border-left:3px solid #c9a84c;padding:9px 13px;
  border-radius:0 6px 6px 0;margin-top:8px;font-size:13px;
}}
.insight:first-child{{margin-top:0;}}

/* ── Data Cleaning section ───────────────────────────────────────────────── */
.clean-banner{{
  display:flex;align-items:center;gap:14px;
  background:linear-gradient(90deg,#eaf5ea,#f7fcf7);
  border:1.5px solid #7ec87e;border-radius:10px;
  padding:14px 18px;margin-bottom:20px;
}}
.clean-banner .cb-icon{{font-size:28px;}}
.clean-banner .cb-text strong{{color:#1a6b1a;font-size:14px;}}
.clean-banner .cb-text span{{font-size:12px;color:#57606a;display:block;margin-top:2px;}}

.clean-kpi-row{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:20px;}}
.ckpi{{
  background:#fff;border:1px solid #d4c090;border-radius:8px;
  padding:12px 14px;text-align:center;
}}
.ckpi .ck-val{{font-size:24px;font-weight:700;margin-bottom:2px;}}
.ckpi .ck-lbl{{font-size:11px;color:#57606a;text-transform:uppercase;letter-spacing:.04em;}}
.ckpi.ok  .ck-val{{color:#1a6b1a;}}
.ckpi.warn .ck-val{{color:#c9a84c;}}
.ckpi.bad .ck-val{{color:#c0392b;}}
.ckpi.info .ck-val{{color:#1a3a8f;}}

/* step cards */
.step-list{{display:flex;flex-direction:column;gap:12px;}}
.step-card{{
  display:grid;grid-template-columns:32px 1fr;gap:0 12px;
  background:#fff;border:1px solid #d4c090;border-radius:8px;
  padding:14px 16px;align-items:start;
}}
.step-num{{
  width:32px;height:32px;border-radius:50%;
  display:flex;align-items:center;justify-content:center;
  font-size:13px;font-weight:700;color:#fff;
  background:linear-gradient(135deg,#1a3a8f,#2a52b0);
  flex-shrink:0;
}}
.step-title{{font-size:13px;font-weight:700;color:#0a1f5c;margin-bottom:6px;}}
.step-action{{font-size:12.5px;color:#1f2328;margin-bottom:8px;}}
.before-after{{display:flex;gap:10px;margin-top:4px;}}
.ba-box{{
  flex:1;border-radius:6px;padding:7px 10px;font-size:12px;line-height:1.5;
}}
.ba-box .ba-label{{font-size:10px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;margin-bottom:3px;}}
.ba-before{{background:#fff5f5;border:1px solid #f5b8b8;}}
.ba-before .ba-label{{color:#a83232;}}
.ba-after{{background:#f0faf0;border:1px solid #90d090;}}
.ba-after .ba-label{{color:#1a6b1a;}}

/* zero note box */
.note-box{{
  background:#fffbea;border:1px solid #e8d87a;border-radius:8px;
  padding:12px 16px;font-size:12.5px;color:#5a4a00;margin-top:16px;
  display:flex;gap:10px;align-items:flex-start;
}}
.note-box .note-icon{{font-size:18px;flex-shrink:0;margin-top:1px;}}

/* ── Data Distribution section ───────────────────────────────────────────── */
.dist-col-block{{margin-bottom:28px;}}
.dist-col-header{{
  display:flex;align-items:center;gap:10px;
  margin-bottom:10px;padding-bottom:8px;
  border-bottom:2px solid #e5e7eb;
}}
.dist-type-badge{{
  display:inline-block;padding:2px 10px;border-radius:10px;
  font-size:11px;font-weight:700;
}}
.dist-type-numerical{{background:#dce8ff;color:#1a3a8f;border:1px solid #90b4f0;}}
.dist-type-categorical{{background:#d4f5e8;color:#0f6648;border:1px solid #80d4b0;}}
.dist-col-title{{font-size:14px;font-weight:700;color:#0a1f5c;}}
.dist-stat-row{{
  display:grid;grid-template-columns:repeat(5,1fr);gap:8px;
  margin-bottom:12px;
}}
.dstat{{
  background:linear-gradient(160deg,#fff 55%,#f5edd8 100%);
  border:1px solid #d4c090;border-radius:7px;
  padding:9px 10px;text-align:center;
}}
.dstat .ds-val{{font-size:16px;font-weight:700;color:#1a3a8f;}}
.dstat .ds-lbl{{font-size:10px;color:#57606a;text-transform:uppercase;letter-spacing:.04em;margin-top:2px;}}
.dstat.skew-warn .ds-val{{color:#c0392b;}}
.dstat.outlier-warn .ds-val{{color:#c9a84c;}}
.shape-tag{{
  display:inline-block;padding:3px 12px;border-radius:12px;
  font-size:11.5px;font-weight:600;margin-bottom:12px;
}}
.shape-right{{background:#fff0e8;color:#c05a00;border:1px solid #f5b880;}}
.shape-left{{background:#e8f0ff;color:#1a3a8f;border:1px solid #90b4f0;}}
.shape-normal{{background:#e8fff0;color:#0f6648;border:1px solid #80d4b0;}}
.dist-chart-wrap{{width:100%;border-radius:8px;overflow:hidden;border:1px solid #e5e7eb;}}
.dist-chart-wrap img{{width:100%;display:block;}}
.cat-vc-row{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px;font-size:12px;}}
.cat-vc-pill{{
  background:#f5f5f5;border:1px solid #d0d0d0;
  border-radius:10px;padding:2px 10px;color:#1f2328;
}}
.dist-divider{{border:none;border-top:1px solid #e5e7eb;margin:24px 0;}}

/* ── Correlation section ─────────────────────────────────────────────────── */
.corr-intro{{font-size:13px;color:#57606a;margin-bottom:20px;line-height:1.7;}}
.corr-matrix-wrap{{overflow-x:auto;margin-bottom:24px;}}
.corr-tbl{{border-collapse:collapse;font-size:13px;width:100%;}}
.corr-tbl th{{
  background:linear-gradient(90deg,#0a1f5c,#1a3a8f);color:#f0d080;
  font-weight:600;padding:10px 14px;text-align:center;
  border:1px solid #2a52b0;
}}
.corr-tbl th.row-head{{text-align:left;min-width:180px;}}
.corr-tbl td{{padding:10px 14px;text-align:center;font-weight:700;font-size:13px;border:1px solid #e5e7eb;}}
.corr-tbl td.row-label{{text-align:left;font-weight:600;color:#0a1f5c;background:#f7f8fa;border-right:2px solid #c9a84c;}}
.cv-vhigh{{background:#2a7a2a;color:#fff;}}
.cv-high{{background:#5ab85a;color:#fff;}}
.cv-mod{{background:#a8d8a8;color:#1f2328;}}
.cv-weak{{background:#e8f5e8;color:#1f2328;}}
.cv-neg-weak{{background:#f5e8e8;color:#1f2328;}}
.cv-neg-mod{{background:#f0a8a8;color:#1f2328;}}
.cv-neg-high{{background:#d85a5a;color:#fff;}}
.cv-neg-vhigh{{background:#a82a2a;color:#fff;}}
.cv-negl{{background:#f7f8fa;color:#888;}}
.cv-diag{{background:linear-gradient(135deg,#0a1f5c,#1a3a8f);color:#f0d080;}}
.pair-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:22px;}}
.pair-card{{background:#fff;border:1px solid #d4c090;border-radius:9px;padding:14px 16px;display:flex;flex-direction:column;gap:6px;}}
.pair-cols{{font-size:11px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.04em;}}
.pair-r{{font-size:26px;font-weight:700;}}
.pair-r.r-pos{{color:#1a6b1a;}}
.pair-r.r-neg{{color:#c0392b;}}
.pair-r.r-negl{{color:#888;}}
.pair-interp{{font-size:12px;color:#57606a;line-height:1.5;}}
.pair-insight{{font-size:12px;color:#3a2a00;background:#fffbea;border:1px solid #e8d87a;border-radius:5px;padding:5px 9px;margin-top:4px;}}
.scatter-wrap{{border:1px solid #e5e7eb;border-radius:8px;overflow:hidden;margin-bottom:14px;}}
.scatter-wrap img{{width:100%;display:block;}}
.heatmap-wrap{{border:1px solid #e5e7eb;border-radius:8px;overflow:hidden;margin-bottom:20px;}}
.heatmap-wrap img{{width:100%;display:block;}}

/* ── Right controls panel (20%) ──────────────────────────────────────────── */
.rpanel{{
  width:20%;min-width:170px;
  background:linear-gradient(180deg,#122a70 0%,#0a1f5c 100%);
  border-left:2px solid rgba(201,168,76,.4);
  overflow-y:auto;padding:16px 14px;
}}
.rpanel .rhead{{
  font-size:10px;font-weight:700;letter-spacing:.1em;
  color:#c9a84c;text-transform:uppercase;padding-bottom:8px;
  border-bottom:1px solid rgba(201,168,76,.3);margin-bottom:12px;
}}
.stat-pill{{
  background:rgba(255,255,255,.07);border:1px solid rgba(201,168,76,.25);
  border-radius:7px;padding:10px 12px;margin-bottom:8px;
}}
.stat-pill .sp-label{{font-size:11px;color:#c9c9e0;}}
.stat-pill .sp-val{{font-size:19px;font-weight:700;color:#f0d080;margin-top:1px;}}
.stat-pill .sp-sub{{font-size:10px;color:#8899bb;}}
.divider{{border:none;border-top:1px solid rgba(201,168,76,.2);margin:12px 0;}}
.legend-item{{display:flex;align-items:center;gap:8px;margin-bottom:7px;font-size:12px;color:#c9c9e0;}}
.leg-dot{{width:10px;height:10px;border-radius:50%;flex-shrink:0;}}
.tip-box{{
  background:rgba(201,168,76,.12);border:1px solid rgba(201,168,76,.3);
  border-radius:7px;padding:10px 12px;font-size:12px;color:#d8d0c0;
  line-height:1.5;margin-top:8px;
}}

/* footer */
.footer{{
  text-align:center;font-size:11px;color:#8899bb;
  border-top:1px solid rgba(201,168,76,.2);
  padding:14px 0 4px;margin-top:28px;
}}
</style>
</head>
<body>

<!-- ══ TOP BAR ══════════════════════════════════════════════════════════════ -->
<div class="topbar">
  <h1>&#127758; Unemployment in India — Analysis Report</h1>
  <span class="meta">{s["total_records"]} records &nbsp;|&nbsp; {s["total_regions"]} states/UTs &nbsp;|&nbsp; {s["date_range"]} &nbsp;|&nbsp; Source: CMIE</span>
</div>

<!-- ══ 3-PANEL SHELL ════════════════════════════════════════════════════════ -->
<div class="shell">

  <!-- ── LEFT NAV (20%) ─────────────────────────────────────────────── -->
  <nav class="lnav">
    <div class="nav-section">Overview</div>
    <div class="nav-item active" data-target="sec-dataset">
      <span class="nav-icon">&#128196;</span>About Data
    </div>
    <div class="nav-item" data-target="sec-cleaning">
      <span class="nav-icon">&#129529;</span>Data Cleaning
    </div>
    <div class="nav-item" data-target="sec-distribution">
      <span class="nav-icon">&#128200;</span>Distribution
    </div>
    <div class="nav-item" data-target="sec-correlation">
      <span class="nav-icon">&#128279;</span>Correlation
    </div>
    <div class="nav-item" data-target="sec-kpi">
      <span class="nav-icon">&#128200;</span>Key Metrics
    </div>

    <div class="nav-section">Analysis</div>
    <div class="nav-item" data-target="sec-trend">
      <span class="nav-icon">&#128201;</span>Monthly Trend
    </div>
    <div class="nav-item" data-target="sec-covid">
      <span class="nav-icon">&#128737;</span>COVID-19 Impact
    </div>
    <div class="nav-item" data-target="sec-states">
      <span class="nav-icon">&#127758;</span>State Rankings
    </div>
    <div class="nav-item" data-target="sec-rural">
      <span class="nav-icon">&#127968;</span>Rural vs Urban
    </div>

    <div class="nav-section">Deep Dive</div>
    <div class="nav-item" data-target="sec-dist">
      <span class="nav-icon">&#128202;</span>Distribution
    </div>
    <div class="nav-item" data-target="sec-boxplot">
      <span class="nav-icon">&#128208;</span>Box Plot
    </div>
    <div class="nav-item" data-target="sec-heatmap">
      <span class="nav-icon">&#127777;</span>Heatmap
    </div>

    <div class="nav-section">Summary</div>
    <div class="nav-item" data-target="sec-stats">
      <span class="nav-icon">&#128203;</span>Statistics Table
    </div>
    <div class="nav-item" data-target="sec-insights">
      <span class="nav-icon">&#128161;</span>Key Insights
    </div>
  </nav>

  <!-- ── CENTRE CONTENT (60%) ───────────────────────────────────────── -->
  <main class="content">

    <!-- SECTION: About Data -->
    <div id="sec-dataset" class="section active">
      <div class="card">
        <h2>About the Data</h2>
        <p style="font-size:13px;color:#57606a;margin-bottom:16px;line-height:1.7;">
          This dataset, sourced from the <strong>Centre for Monitoring Indian Economy (CMIE)</strong>, tracks
          monthly unemployment across <strong>{s["total_regions"]} Indian states and Union Territories</strong>
          from <strong>{s["date_range"]}</strong>. It captures both Rural and Urban dimensions, covering
          <strong>{s["total_records"]} observations</strong> across 7 columns — enabling regional, temporal,
          and area-wise analysis of employment health in India.
        </p>

        <!-- colour-type legend chips -->
        <div class="col-type-chips">
          <span class="chip chip-categorical">&#9632; Categorical</span>
          <span class="chip chip-numerical">&#9632; Numerical</span>
          <span class="chip chip-unique">&#9632; Unique / Date</span>
        </div>

        <!-- data table: 7 rows fixed, rest scrollable -->
        <div class="table-wrap">
          <table class="data-tbl">
            <thead><tr>{preview_header_html}</tr></thead>
            <tbody>{preview_body_html}</tbody>
          </table>
        </div>
        <p style="font-size:11px;color:#8899aa;margin-top:6px;">
          Showing all {len(all_preview_rows)} rows &nbsp;&middot;&nbsp; First 7 rows visible &nbsp;&middot;&nbsp; Scroll down inside the table for more &nbsp;&middot;&nbsp; Scroll right for all columns
        </p>

        <!-- column descriptions -->
        <div class="col-legend">
          <div class="col-legend-title">Column Descriptions</div>
          {col_legend_html}
        </div>
      </div>
    </div>

    <!-- SECTION: Data Cleaning -->
    <div id="sec-cleaning" class="section">
      <div class="card">
        <h2>Data Cleaning</h2>
        <p style="font-size:13px;color:#57606a;margin-bottom:16px;line-height:1.7;">
          Before analysis, the raw CSV was inspected for data quality issues.
          Several structural problems were found and resolved — primarily blank rows introduced by
          the CSV export, leading whitespace in column names and cell values, and an unparsed date column.
          The underlying measurement data had <strong>no missing values, no invalid entries</strong>, and
          no duplicate observations.
        </p>

        <!-- green "data is clean" banner -->
        <div class="clean-banner">
          <div class="cb-icon">&#10003;</div>
          <div class="cb-text">
            <strong>Dataset is clean and ready for analysis</strong>
            <span>All issues were structural/formatting in nature — no measurement values were altered, imputed, or removed.</span>
          </div>
        </div>

        <!-- before / after KPIs -->
        <div class="clean-kpi-row">
          <div class="ckpi bad">
            <div class="ck-val">{s["cleaning_audit"]["raw_rows"]}</div>
            <div class="ck-lbl">Raw Rows</div>
          </div>
          <div class="ckpi ok">
            <div class="ck-val">{s["cleaning_audit"]["clean_rows"]}</div>
            <div class="ck-lbl">Clean Rows</div>
          </div>
          <div class="ckpi warn">
            <div class="ck-val">{s["cleaning_audit"]["rows_dropped"]}</div>
            <div class="ck-lbl">Rows Dropped</div>
          </div>
          <div class="ckpi info">
            <div class="ck-val">{s["cleaning_audit"]["duplicate_rows"]}</div>
            <div class="ck-lbl">Duplicates Found</div>
          </div>
        </div>

        <!-- step-by-step cleaning cards -->
        <h3 style="margin-bottom:12px;">Cleaning Steps</h3>
        <div class="step-list">
          {cleaning_steps_html}
        </div>

        <!-- zero-value note -->
        <div class="note-box">
          <div class="note-icon">&#9888;</div>
          <div>
            <strong>Note on zero unemployment values:</strong>&nbsp;
            {s["cleaning_audit"]["zero_unemployment"]} records have an Unemployment Rate of 0.0%.
            {s["cleaning_audit"]["zero_unemployment_note"]}.
            These were <strong>retained as-is</strong>.
          </div>
        </div>
      </div>
    </div>

    <!-- SECTION: Data Distribution -->
    <div id="sec-distribution" class="section">
      <div class="card">
        <h2>Data Distribution</h2>
        <p style="font-size:13px;color:#57606a;margin-bottom:20px;line-height:1.7;">
          Each column is examined for its distribution shape.
          Numerical columns show a <strong>Histogram</strong> (with mean &amp; median lines) and a
          <strong>Box Plot</strong> (with IQR, whiskers and outliers) side-by-side, along with
          skewness, kurtosis and outlier counts.
          Categorical columns show a <strong>value-count bar chart</strong>.
        </p>
        {distribution_section_html}
      </div>
    </div>

    <!-- SECTION: Correlation -->
    <div id="sec-correlation" class="section">
      <div class="card">
        <h2>Data Correlation</h2>
        <p class="corr-intro">
          Pearson correlation coefficients measure the <strong>linear relationship</strong> between
          each pair of numerical columns. Values range from <strong>−1</strong> (perfect negative)
          to <strong>+1</strong> (perfect positive); values near <strong>0</strong> indicate no
          linear relationship. Only the three numerical columns are included.
          Each scatter plot is coloured by <span style="color:#3b82d4;font-weight:600;">&#9632; Rural</span>
          and <span style="color:#e05c3a;font-weight:600;">&#9632; Urban</span> to reveal area-wise patterns,
          with a dashed black overall regression line.
        </p>

        <!-- colour legend bar -->
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px;font-size:12px;align-items:center;">
          <span style="font-weight:600;color:#57606a;">Colour scale:</span>
          <span style="background:#2a7a2a;color:#fff;padding:2px 10px;border-radius:4px;">≥ 0.90 Very Strong +</span>
          <span style="background:#5ab85a;color:#fff;padding:2px 10px;border-radius:4px;">≥ 0.70 Strong +</span>
          <span style="background:#a8d8a8;padding:2px 10px;border-radius:4px;">≥ 0.50 Moderate +</span>
          <span style="background:#e8f5e8;padding:2px 10px;border-radius:4px;">≥ 0.30 Weak +</span>
          <span style="background:#f7f8fa;color:#888;padding:2px 10px;border-radius:4px;">−0.30→0.30 Negligible</span>
          <span style="background:#f5e8e8;padding:2px 10px;border-radius:4px;">≤ −0.30 Weak −</span>
          <span style="background:#d85a5a;color:#fff;padding:2px 10px;border-radius:4px;">≤ −0.70 Strong −</span>
        </div>

        <!-- correlation matrix table -->
        <h3 style="margin-bottom:10px;">Pearson Correlation Matrix</h3>
        {corr_matrix_html}

        <!-- heatmap chart -->
        <div class="heatmap-wrap">
          <img src="{img('charts/corr_heatmap.png')}" alt="Correlation Heatmap">
        </div>

        <!-- pair summary cards -->
        <h3 style="margin:18px 0 10px;">Column-pair Summary</h3>
        {corr_pairs_html}

        <!-- scatter plots -->
        <h3 style="margin-bottom:10px;">Scatter Plots — coloured by Area</h3>
        {_scatter_imgs}
      </div>
    </div>

    <!-- SECTION: Key Metrics -->
    <div id="sec-kpi" class="section">
      <div class="kpi-grid">
        <div class="kpi">
          <div class="lbl">Total Records</div>
          <div class="val">{s["total_records"]}</div>
          <div class="sub">after cleaning</div>
        </div>
        <div class="kpi">
          <div class="lbl">Regions Covered</div>
          <div class="val">{s["total_regions"]}</div>
          <div class="sub">states &amp; UTs</div>
        </div>
        <div class="kpi">
          <div class="lbl">Period</div>
          <div class="val" style="font-size:17px;margin-top:5px;">{s["date_range"]}</div>
          <div class="sub">monthly data</div>
        </div>
        <div class="kpi red">
          <div class="lbl">Avg Unemployment</div>
          <div class="val">{s["overall_avg_unemployment"]}%</div>
          <div class="sub">all India average</div>
        </div>
        <div class="kpi red">
          <div class="lbl">Peak Unemployment</div>
          <div class="val">{s["overall_max_unemployment"]}%</div>
          <div class="sub">highest single record</div>
        </div>
        <div class="kpi gold">
          <div class="lbl">Min Unemployment</div>
          <div class="val">{s["overall_min_unemployment"]}%</div>
          <div class="sub">lowest single record</div>
        </div>
        <div class="kpi">
          <div class="lbl">Rural Average</div>
          <div class="val">{s["area_avg"]["Rural"]}%</div>
          <div class="sub">rural areas</div>
        </div>
        <div class="kpi red">
          <div class="lbl">Urban Average</div>
          <div class="val">{s["area_avg"]["Urban"]}%</div>
          <div class="sub">urban areas</div>
        </div>
        <div class="kpi gold">
          <div class="lbl">Rural-Urban Gap</div>
          <div class="val">{round(s["area_avg"]["Urban"]-s["area_avg"]["Rural"],2)}%</div>
          <div class="sub">urban higher</div>
        </div>
      </div>
    </div>

    <!-- SECTION: Monthly Trend -->
    <div id="sec-trend" class="section">
      <div class="card">
        <h2>Monthly Average Unemployment Rate — India</h2>
        <h3>May 2019 to Jun 2020 (Red dashed line = COVID Lockdown, Apr 2020)</h3>
        <img class="chart-img" src="{img('charts/01_monthly_trend.png')}" alt="Monthly Trend">
      </div>
    </div>

    <!-- SECTION: COVID-19 Impact -->
    <div id="sec-covid" class="section">
      <div class="covid-box">
        <h2>COVID-19 Impact on Unemployment</h2>
        <p style="font-size:13px;color:#57606a;">The national lockdown (April 2020) caused unemployment to more than double across India.</p>
        <div class="covid-row">
          <div class="cstat"><div class="cl">Pre-COVID Average</div><div class="cv pre">{s["pre_covid_avg"]}%</div></div>
          <div class="cstat"><div class="cl">Post-COVID Average</div><div class="cv post">{s["post_covid_avg"]}%</div></div>
          <div class="cstat"><div class="cl">Increase</div><div class="cv chg">+{round(s["post_covid_avg"]-s["pre_covid_avg"],2)}%</div></div>
        </div>
      </div>
      <div class="card">
        <h2>Pre vs Post COVID Comparison</h2>
        <img class="chart-img" src="{img('charts/07_covid_impact.png')}" alt="COVID Impact">
      </div>
    </div>

    <!-- SECTION: State Rankings -->
    <div id="sec-states" class="section">
      <div class="two-col">
        <div class="card">
          <h2>Top 10 — Highest Unemployment</h2>
          <table class="gen">
            <tr><th>State / UT</th><th>Avg Rate</th></tr>
            {top10_rows}
          </table>
        </div>
        <div class="card">
          <h2>Bottom 5 — Lowest Unemployment</h2>
          <table class="gen">
            <tr><th>State / UT</th><th>Avg Rate</th></tr>
            {bottom5_rows}
          </table>
        </div>
      </div>
      <div class="card">
        <h2>Top 10 States Chart</h2>
        <img class="chart-img" src="{img('charts/02_top10_states.png')}" alt="Top 10 States">
      </div>
    </div>

    <!-- SECTION: Rural vs Urban -->
    <div id="sec-rural" class="section">
      <div class="card">
        <h2>Rural vs Urban Unemployment</h2>
        <img class="chart-img" src="{img('charts/03_rural_vs_urban.png')}" alt="Rural vs Urban">
      </div>
    </div>

    <!-- SECTION: Distribution -->
    <div id="sec-dist" class="section">
      <div class="card">
        <h2>Distribution of Unemployment Rate</h2>
        <h3>Red dashed line = national mean ({s["overall_avg_unemployment"]}%)</h3>
        <img class="chart-img" src="{img('charts/04_distribution.png')}" alt="Distribution">
      </div>
    </div>

    <!-- SECTION: Box Plot -->
    <div id="sec-boxplot" class="section">
      <div class="card">
        <h2>State-wise Unemployment Distribution (Box Plot)</h2>
        <img class="chart-img" src="{img('charts/05_boxplot_states.png')}" alt="Boxplot">
      </div>
    </div>

    <!-- SECTION: Heatmap -->
    <div id="sec-heatmap" class="section">
      <div class="card">
        <h2>Heatmap — Unemployment by Region &amp; Month</h2>
        <img class="chart-img" src="{img('charts/06_heatmap.png')}" alt="Heatmap">
      </div>
    </div>

    <!-- SECTION: Statistics -->
    <div id="sec-stats" class="section">
      <div class="card">
        <h2>Descriptive Statistics — Unemployment Rate (%)</h2>
        <table class="gen">
          <tr><th>Metric</th><th>Value</th></tr>
          {stats_rows}
        </table>
      </div>
    </div>

    <!-- SECTION: Key Insights -->
    <div id="sec-insights" class="section">
      <div class="card">
        <h2>Key Insights</h2>
        <div class="insight">1. <strong>COVID-19 shock:</strong> Unemployment nearly doubled from {s["pre_covid_avg"]}% (pre-COVID) to {s["post_covid_avg"]}% (post-COVID) — a rise of +{round(s["post_covid_avg"]-s["pre_covid_avg"],2)} percentage points after the April 2020 lockdown.</div>
        <div class="insight">2. <strong>Tripura leads highest unemployment</strong> at 28.35%, followed by Haryana (26.28%) and Jharkhand (20.58%).</div>
        <div class="insight">3. <strong>Meghalaya is the most employed</strong> state with just 4.80% average unemployment, followed by Odisha (5.66%).</div>
        <div class="insight">4. <strong>Urban vs Rural gap:</strong> Urban unemployment ({s["area_avg"]["Urban"]}%) is {round(s["area_avg"]["Urban"]-s["area_avg"]["Rural"],2)} points higher than Rural ({s["area_avg"]["Rural"]}%), indicating structural urban job market stress.</div>
        <div class="insight">5. <strong>High variability:</strong> Std dev = {stats["std"]}%, range 0% to {stats["max"]}%, reflecting extreme regional and temporal differences.</div>
      </div>
    </div>

    <div class="footer">Made with IBM Bob</div>
  </main>

  <!-- ── RIGHT CONTROLS PANEL (20%) ─────────────────────────────────── -->
  <aside class="rpanel">
    <div class="rhead">At a Glance</div>

    <div class="stat-pill">
      <div class="sp-label">Avg Unemployment</div>
      <div class="sp-val">{s["overall_avg_unemployment"]}%</div>
      <div class="sp-sub">all India</div>
    </div>
    <div class="stat-pill">
      <div class="sp-label">COVID Spike</div>
      <div class="sp-val" style="color:#f87171;">+{round(s["post_covid_avg"]-s["pre_covid_avg"],2)}%</div>
      <div class="sp-sub">Apr 2020 impact</div>
    </div>
    <div class="stat-pill">
      <div class="sp-label">Peak Rate</div>
      <div class="sp-val" style="color:#f87171;">{s["overall_max_unemployment"]}%</div>
      <div class="sp-sub">highest record</div>
    </div>
    <div class="stat-pill">
      <div class="sp-label">Urban vs Rural</div>
      <div class="sp-val">{s["area_avg"]["Urban"]}% / {s["area_avg"]["Rural"]}%</div>
      <div class="sp-sub">urban / rural avg</div>
    </div>

    <hr class="divider">
    <div class="rhead">Legend</div>
    <div class="legend-item"><div class="leg-dot" style="background:#1a3a8f;"></div>Pre-COVID period</div>
    <div class="legend-item"><div class="leg-dot" style="background:#c0392b;"></div>Post-COVID period</div>
    <div class="legend-item"><div class="leg-dot" style="background:#c9a84c;"></div>Change / Delta</div>
    <div class="legend-item"><div class="leg-dot" style="background:#1a7a4a;"></div>Low unemployment</div>

    <hr class="divider">
    <div class="rhead">About</div>
    <div class="tip-box">
      Dataset: CMIE (Centre for Monitoring Indian Economy)<br><br>
      Period: May 2019 – Jun 2020<br><br>
      Covers: 28 states &amp; UTs, Rural + Urban split, monthly frequency.
    </div>

    <hr class="divider">
    <div class="rhead">Navigate</div>
    <div class="tip-box" style="font-size:11px;">
      Use the left panel to jump between sections of the analysis story.
    </div>
  </aside>

</div><!-- end shell -->

<script>
(function(){{
  var items = document.querySelectorAll('.nav-item');
  items.forEach(function(item){{
    item.addEventListener('click', function(){{
      // deactivate all
      items.forEach(function(i){{ i.classList.remove('active'); }});
      document.querySelectorAll('.section').forEach(function(s){{ s.classList.remove('active'); }});
      // activate clicked
      item.classList.add('active');
      var target = item.getAttribute('data-target');
      var sec = document.getElementById(target);
      if(sec){{ sec.classList.add('active'); }}
      // scroll content area back to top
      document.querySelector('.content').scrollTop = 0;
    }});
  }});
}})();
</script>
</body>
</html>"""

with open("Unemployment_India_Report.html", "w", encoding="utf-8") as f:
    f.write(html)

print("Report generated: Unemployment_India_Report.html")
