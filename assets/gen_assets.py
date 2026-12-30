#!/usr/bin/env python3
"""Generate self-contained SVG assets for the SriDevHQ profile README.

Outputs (all plain SVG, no external fonts/CDNs required):
  assets/banner.svg      - typing-style animated header banner
  assets/languages.svg   - donut chart: language / focus breakdown
  assets/workflow.svg    - donut chart: weekly workflow time split
  assets/footer.svg      - decorative footer wave

Run: python3 assets/gen_assets.py
"""

import html
import math
import os

OUT = os.path.dirname(os.path.abspath(__file__))

FONT = ("-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, "
        "Helvetica, Arial, sans-serif")
MONO = ("ui-monospace, SFMono-Regular, Menlo, Consolas, "
        "'Liberation Mono', monospace")


def write(name, body):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(body)
    print(f"wrote {path} ({len(body)} bytes)")


# --------------------------------------------------------------------------
# 1. Banner - gradient header with a typed-out terminal line
# --------------------------------------------------------------------------
banner = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="220" viewBox="0 0 900 220" role="img" aria-label="SriDevHQ - developer, automation and data tooling">
  <title>SriDevHQ</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0b1220"/>
      <stop offset="55%" stop-color="#111c33"/>
      <stop offset="100%" stop-color="#1b2a4a"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#818cf8"/>
      <stop offset="100%" stop-color="#f472b6"/>
    </linearGradient>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </linearGradient>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="6" result="b"/>
      <feMerge>
        <feMergeNode in="b"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <rect width="900" height="220" rx="18" fill="url(#bg)"/>
  <rect x="0.75" y="0.75" width="898.5" height="218.5" rx="18" fill="none"
        stroke="#38bdf8" stroke-opacity="0.35" stroke-width="1.5"/>
  <rect x="0" y="0" width="900" height="120" rx="18" fill="url(#fade)"/>

  <!-- faint grid -->
  <g stroke="#7dd3fc" stroke-opacity="0.07" stroke-width="1">
    <path d="M0 55h900M0 110h900M0 165h900"/>
    <path d="M120 0v220M300 0v220M480 0v220M660 0v220M840 0v220"/>
  </g>

  <!-- window dots -->
  <g>
    <circle cx="34" cy="32" r="6" fill="#f87171"/>
    <circle cx="54" cy="32" r="6" fill="#fbbf24"/>
    <circle cx="74" cy="32" r="6" fill="#34d399"/>
  </g>

  <text x="450" y="106" text-anchor="middle" font-family="{FONT}"
        font-size="60" font-weight="800" fill="url(#accent)"
        letter-spacing="1.5" filter="url(#glow)">SriDevHQ</text>

  <text x="450" y="140" text-anchor="middle" font-family="{FONT}"
        font-size="17" font-weight="500" fill="#cbd5e1" letter-spacing="0.4">
    Developer &#183; Automation &amp; Data Tooling
  </text>

  <!-- typing line -->
  <text x="450" y="182" text-anchor="middle" font-family="{MONO}"
        font-size="14" fill="#7dd3fc">
    <tspan opacity="0.55">$</tspan> <tspan>
      building small tools that delete busywork<tspan fill="#818cf8">_</tspan></tspan>
    <animate attributeName="opacity" values="1;0.25;1" dur="1.1s"
             repeatCount="indefinite"/>
  </text>

  <rect x="0" y="0" width="900" height="220" rx="18" fill="none"
        stroke="url(#accent)" stroke-opacity="0.55" stroke-width="0"/>
</svg>
"""


# --------------------------------------------------------------------------
# Donut chart helper
# --------------------------------------------------------------------------
def donut(title, subtitle, data, unit="%"):
    """data: list of (label, value, color) - values must sum to 100.

    title/subtitle are plain text; labels may contain HTML entities.
    """
    alt = html.escape(f"{title} - {subtitle}", quote=True)
    title_txt = html.escape(title)
    subtitle_txt = html.escape(subtitle)
    w, h = 760, 380
    cx, cy, r, sw = 210, 200, 118, 34
    circ = 2 * math.pi * r
    total = sum(v for _, v, _ in data)

    segs, offset = [], 0.0
    for label, value, color in data:
        frac = value / total if total else 0
        length = circ * frac
        segs.append(
            f'    <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" '
            f'stroke="{color}" stroke-width="{sw}"\n'
            f'            stroke-dasharray="{length:.2f} {circ - length:.2f}"\n'
            f'            stroke-dashoffset="{-offset:.2f}" '
            f'stroke-linecap="butt" transform="rotate(-90 {cx} {cy})">\n'
            f'      <title>{label}: {value:g}{unit}</title>\n'
            f'    </circle>'
        )
        offset += length

    # legend
    rows = []
    y = 118
    for label, value, color in data:
        rows.append(
            f'  <rect x="430" y="{y}" width="14" height="14" rx="4" fill="{color}"/>'
            f'\n  <text x="456" y="{y + 12}" font-family="{FONT}" font-size="15"'
            f' fill="#e2e8f0">{label}</text>'
            f'\n  <text x="712" y="{y + 12}" text-anchor="end" font-family="{MONO}"'
            f' font-size="14" fill="#94a3b8">{value:g}{unit}</text>'
        )
        y += 36


    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{alt}">
  <title>{alt}</title>
  <defs>
    <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0e1729"/>
      <stop offset="100%" stop-color="#16233c"/>
    </linearGradient>
  </defs>

  <rect width="{w}" height="{h}" rx="16" fill="url(#panel)"/>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="16"
        fill="none" stroke="#38bdf8" stroke-opacity="0.3" stroke-width="1.5"/>

  <text x="32" y="46" font-family="{FONT}" font-size="19" font-weight="700"
        fill="#f1f5f9">{title_txt}</text>
  <text x="32" y="68" font-family="{FONT}" font-size="13" fill="#7c8ba1">{subtitle_txt}</text>

  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#1f2d47" stroke-width="{sw}"/>
{chr(10).join(segs)}

  <text x="{cx}" y="{cy - 4}" text-anchor="middle" font-family="{FONT}"
        font-size="15" fill="#94a3b8">{data[0][0]}</text>
  <text x="{cx}" y="{cy + 24}" text-anchor="middle" font-family="{FONT}"
        font-size="26" font-weight="800" fill="#f1f5f9">{data[0][1]:g}{unit}</text>

{chr(10).join(rows)}

  <line x1="430" y1="{y - 22}" x2="712" y2="{y - 22}" stroke="#233350"/>
  <text x="430" y="{y + 8}" font-family="{FONT}" font-size="12" fill="#64748b">
    Editable sample data &#183; see assets/gen_assets.py
  </text>
</svg>
"""


languages = donut(
    "Language & Focus Breakdown",
    "How time is split across the stack (sample profile data)",
    [
        ("Python &#183; data &amp; automation", 40, "#38bdf8"),
        ("TypeScript / JavaScript", 28, "#818cf8"),
        ("SQL &amp; analytics", 14, "#f472b6"),
        ("HTML / CSS &amp; UI", 10, "#34d399"),
        ("Bash &amp; tooling", 8, "#fbbf24"),
    ],
)

workflow = donut(
    "Workflow Time Split",
    "A typical shipping week (sample profile data)",
    [
        ("Writing code", 45, "#34d399"),
        ("Automation &amp; glue scripts", 22, "#38bdf8"),
        ("Review &amp; docs", 13, "#818cf8"),
        ("Debugging &amp; cleanup", 12, "#f472b6"),
        ("Planning &amp; notes", 8, "#fbbf24"),
    ],
)

footer = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="60" viewBox="0 0 900 60" role="img" aria-label="Decorative footer wave">
  <title>Footer wave</title>
  <defs>
    <linearGradient id="wave" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.75"/>
      <stop offset="50%" stop-color="#818cf8" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#f472b6" stop-opacity="0.75"/>
    </linearGradient>
  </defs>
  <path d="M0 42 C 150 8, 300 58, 450 34 C 600 10, 750 52, 900 26 L 900 60 L 0 60 Z"
        fill="url(#wave)" fill-opacity="0.28"/>
  <path d="M0 42 C 150 8, 300 58, 450 34 C 600 10, 750 52, 900 26"
        fill="none" stroke="url(#wave)" stroke-width="2.5" stroke-linecap="round"/>
  <circle cx="450" cy="34" r="4" fill="#f1f5f9"/>
</svg>
"""

write("banner.svg", banner)
write("languages.svg", languages)
write("workflow.svg", workflow)
write("footer.svg", footer)
