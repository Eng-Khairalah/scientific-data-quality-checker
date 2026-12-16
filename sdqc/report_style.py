"""Static local styles and vector mark for the printable HTML document."""

from .visualization import INVALID, MISSING, REVIEW, VALID


def report_css() -> str:
    return f"""
:root {{
  --navy: #152943;
  --blue: #2259CE;
  --teal: #0E7490;
  --bg: #F4F7FB;
  --surface: #FFFFFF;
  --surface-alt: #EFF4FB;
  --border: #C7D5E6;
  --text: #152943;
  --muted: #4B637E;
  --valid: {VALID};
  --missing: {MISSING};
  --invalid: {INVALID};
  --review: {REVIEW};
}}
* {{ box-sizing: border-box; }}
html, body {{
  margin: 0;
  padding: 0;
  background: var(--bg);
  color: var(--text);
  font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
  font-size: 16px;
  line-height: 1.5;
  overflow-wrap: anywhere;
  font-variant-numeric: tabular-nums;
}}
.report-shell {{
  max-width: 1120px;
  margin: 0 auto;
  padding: 24px 20px 44px;
}}
.print-bar {{
  background: #E8F0FE;
  border: 1px solid #B6CCF5;
  color: var(--navy);
  border-radius: 8px;
  padding: 10px 14px;
  margin-bottom: 16px;
  font-size: 13px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}}
.report-header {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-top: 4px solid var(--blue);
  border-radius: 10px;
  padding: 20px 22px;
  margin-bottom: 18px;
}}
.brand-row {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}}
.brand-mark {{
  display: flex;
  align-items: center;
  gap: 10px;
}}
.brand-text {{
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--blue);
}}
h1 {{
  margin: 0 0 6px;
  font-size: 26px;
  line-height: 1.25;
  color: var(--navy);
}}
h2 {{
  margin: 0 0 12px;
  font-size: 18px;
  color: var(--navy);
  border-bottom: 2px solid var(--surface-alt);
  padding-bottom: 6px;
}}
h3 {{
  margin: 14px 0 8px;
  font-size: 15px;
  color: var(--navy);
}}
.section {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 18px 20px;
  margin-bottom: 16px;
}}
.meta-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 10px 16px;
  margin-top: 12px;
}}
.meta-item {{
  background: var(--surface-alt);
  border: 1px solid #DCE6F2;
  border-radius: 7px;
  padding: 8px 11px;
}}
.meta-label {{
  display: block;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--muted);
}}
.meta-value {{
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: var(--text);
  overflow-wrap: anywhere;
}}
.kpi-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
  gap: 12px;
  margin: 10px 0 14px;
}}
.kpi-card {{
  background: var(--surface-alt);
  border: 1px solid var(--border);
  border-top: 3px solid var(--blue);
  border-radius: 8px;
  padding: 10px 12px;
  break-inside: avoid;
}}
.kpi-valid {{ border-top-color: var(--valid); }}
.kpi-missing {{ border-top-color: var(--missing); }}
.kpi-invalid {{ border-top-color: var(--invalid); }}
.kpi-review {{ border-top-color: var(--review); }}
.kpi-teal {{ border-top-color: var(--teal); }}
.kpi-label {{
  font-size: 12px;
  color: var(--muted);
  font-weight: 600;
}}
.kpi-val {{
  font-size: 22px;
  font-weight: 700;
  color: var(--navy);
  margin: 2px 0;
}}
.kpi-sub {{
  font-size: 11.5px;
  color: var(--muted);
}}
.table-wrap {{
  overflow-x: auto;
  margin: 10px 0 14px;
}}
table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}}
thead {{
  display: table-header-group;
}}
th, td {{
  border: 1px solid #D4DFEC;
  padding: 7px 9px;
  text-align: left;
  vertical-align: top;
  overflow-wrap: anywhere;
}}
th {{
  background: #E8EFF8;
  color: var(--navy);
  font-weight: 700;
}}
tbody tr:nth-child(even) {{
  background: #FAFBFD;
}}
tr {{
  break-inside: avoid;
}}
.num {{
  text-align: right;
  white-space: nowrap;
}}
code.raw-cell, code.mono {{
  font-family: Consolas, "Cascadia Mono", "Courier New", monospace;
  font-size: 12px;
  background: #EFF4FB;
  border: 1px solid #D5E0EE;
  border-radius: 4px;
  padding: 1px 5px;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}}
code.raw-empty {{
  color: var(--muted);
  font-style: italic;
}}
.badge {{
  display: inline-block;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
  white-space: nowrap;
}}
.badge-valid {{ background: #E3F6EE; color: #055E40; border: 1px solid #A4DFC6; }}
.badge-missing {{ background: #FEF3DC; color: #7C5004; border: 1px solid #F2CE85; }}
.badge-invalid {{ background: #FDE7E7; color: #962222; border: 1px solid #F3B1B1; }}
.badge-review {{ background: #F1EBFE; color: #5932B5; border: 1px solid #CBB6FA; }}
.badge-format {{ background: #E6F0FD; color: #194CA8; border: 1px solid #B2CEFA; }}
.badge-estimate {{ background: #FFF2E0; color: #8A4B00; border: 1px solid #F6C88A; }}
.badge-abstain {{ background: #EDF1F6; color: #3D4E63; border: 1px solid #C6D1DE; }}
.badge-neutral {{ background: #EDF1F6; color: #33465D; border: 1px solid #C6D1DE; }}
.callout {{
  border-left: 4px solid var(--blue);
  background: #F0F5FD;
  padding: 10px 14px;
  border-radius: 6px;
  margin: 10px 0;
  font-size: 13px;
}}
.callout-warn {{
  border-left-color: var(--missing);
  background: #FFF9EB;
  color: #5E3F04;
}}
.callout-rec {{
  border-left-color: var(--teal);
  background: #EFF9FB;
}}
.chart-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr));
  gap: 16px;
  margin-top: 10px;
}}
.chart-card {{
  border: 1px solid #D5E0EE;
  border-radius: 8px;
  padding: 12px 14px;
  background: #FFFFFF;
  margin-bottom: 14px;
  break-inside: avoid;
}}
.chart-title {{
  font-weight: 700;
  color: var(--navy);
  margin-bottom: 4px;
}}
.chart-meta {{
  font-size: 12px;
  color: var(--muted);
  margin-bottom: 8px;
}}
.chart-empty {{
  padding: 14px;
  background: var(--surface-alt);
  border-radius: 6px;
  color: var(--muted);
  font-size: 13px;
}}
.muted {{ color: var(--muted); font-size: 12.5px; }}
ul.clean-list {{
  margin: 8px 0;
  padding-left: 20px;
}}
ul.clean-list li {{
  margin-bottom: 5px;
}}
@media (max-width: 600px) {{
  .report-shell, .report-header, .section, .chart-card {{ padding: 10px; }}
  .meta-grid {{ grid-template-columns: minmax(0, 1fr); }}
  .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .brand-mark {{ min-width: 0; }}
  h1 {{ font-size: 22px; }}
}}
@media print {{
  .table-wrap {{ overflow: visible; }}
  table {{ table-layout: fixed; font-size: 9px; }}
  th, td {{ padding: 3px; }}
  .num, .badge, code.raw-cell {{ white-space: pre-wrap; font-size: 9px; }}
  .badge {{ padding: 1px; }}
  .section, .report-header {{ padding: 8px; }}
  .chart-grid {{ display: block; }}
  .preview th:first-child {{ width: 8%; }}

  @page {{ margin: 14mm; }}
  html, body {{
    background: #FFFFFF !important;
    color: #111827 !important;
    font-size: 11.5px;
  }}
  .report-shell {{
    max-width: 100%;
    padding: 0;
  }}
  .no-print {{ display: none !important; }}
  .section, .report-header, .chart-card {{
    box-shadow: none !important;
    border-color: #CBD5E1 !important;
  }}
  .section {{
    break-inside: auto;
    page-break-inside: auto;
  }}
  h2, h3 {{
    break-after: avoid;
    page-break-after: avoid;
  }}
  .chart-card, .kpi-card, .callout {{
    break-inside: avoid;
    page-break-inside: avoid;
  }}
}}
"""


def brand_svg() -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="34" height="34" viewBox="0 0 34 34" '
        'aria-hidden="true">'
        '<rect width="34" height="34" rx="8" fill="#2259CE"/>'
        '<rect x="7" y="16" width="4.5" height="10" rx="1.5" fill="#FFFFFF"/>'
        '<rect x="14.75" y="8" width="4.5" height="18" rx="1.5" fill="#FFFFFF"/>'
        '<rect x="22.5" y="12" width="4.5" height="14" rx="1.5" fill="#7AF2DE"/>'
        '</svg>'
    )
