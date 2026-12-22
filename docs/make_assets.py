"""Builds the two animated SVGs of the README: docs/setup.svg and docs/flow.svg.

They use system fonts and no filters, so they stay small and load fast. Run: python docs/make_assets.py
"""
from pathlib import Path

HERE = Path(__file__).parent
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "system-ui,-apple-system,'Segoe UI',Roboto,sans-serif"
BG, PANEL, LINE, TEXT, MUTED = "#0d1117", "#161b22", "#30363d", "#e6edf3", "#8b949e"
BLUE, GREEN, YELLOW, PURPLE = "#58a6ff", "#3fb950", "#d29922", "#bc8cff"


def show(cycle, on, off=None, fade=0.25):
    """Opacity animation: hidden, visible from `on` to `off` seconds, then hidden, over a looping cycle."""
    off = cycle - 0.4 if off is None else off
    k = [0, on / cycle, (on + fade) / cycle, off / cycle, min((off + fade) / cycle, 1), 1]
    return (f'<animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" values="0;0;1;1;0;0" '
            f'keyTimes="{";".join(f"{x:.4f}" for x in k)}"/>')


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def setup_svg():
    cycle, w, h = 11, 900, 290
    cmd = "bash setup.sh you/my-training"
    out = [
        (2.2, GREEN, "✓ Created repository you/kaggle-notify on github.com"),
        (3.0, TEXT, "Kaggle key stored as a secret of you/kaggle-notify"),
        (3.8, GREEN, "✓ Created workflow_dispatch event for watch.yml at main"),
        (4.8, TEXT, ""),
        (4.8, BLUE, "Done. you/kaggle-notify checks your notebooks every 10 minutes."),
        (5.6, TEXT, "When one finishes, an issue mentions you and GitHub emails you."),
    ]
    typed_w = len(cmd) * 9.6 + 4
    rows = []
    for i, (t, color, text) in enumerate(out):
        rows.append(f'<text x="28" y="{124 + 26 * i}" fill="{color}" opacity="0">{esc(text)}{show(cycle, t)}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Terminal: bash setup.sh you/my-training creates a private repository, stores the Kaggle key as a secret and starts the first check.">
<style>text{{font-family:{MONO};font-size:16px}}</style>
<defs><clipPath id="type"><rect x="44" y="70" height="30" width="0">
<animate attributeName="width" dur="{cycle}s" repeatCount="indefinite" values="0;0;{typed_w + 2:.0f};{typed_w + 2:.0f};0" keyTimes="0;0.03;{1.6 / cycle:.4f};0.97;1"/></rect></clipPath></defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{BG}" stroke="{LINE}"/>
<path d="M0.5 40V12.5a12 12 0 0 1 12-12h{w - 25}a12 12 0 0 1 12 12V40z" fill="{PANEL}"/>
<circle cx="24" cy="20" r="6" fill="#ff5f56"/><circle cx="44" cy="20" r="6" fill="#ffbd2e"/><circle cx="64" cy="20" r="6" fill="#27c93f"/>
<text x="{w / 2}" y="25" text-anchor="middle" fill="{MUTED}" style="font-size:13px">setup: one command</text>
<text x="28" y="90" fill="{GREEN}">$</text>
<text x="46" y="90" fill="{TEXT}" clip-path="url(#type)">{cmd}</text>
<rect x="{46 + typed_w:.0f}" y="76" width="9" height="18" fill="{TEXT}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>
{''.join(rows)}
</svg>"""


def flow_svg():
    cycle, w, h = 13, 900, 552
    checks = [(0.6, "13:40", "RUNNING", YELLOW), (2.0, "13:50", "RUNNING", YELLOW),
              (3.4, "14:00", "RUNNING", YELLOW), (4.8, "14:10", "COMPLETE", GREEN)]
    log = []
    for i, (t, clock, state, color) in enumerate(checks):
        y = 132 + 34 * i
        log.append(f'<g opacity="0">{show(cycle, t)}<text x="44" y="{y}" fill="{MUTED}">{clock}</text>'
                   f'<text x="104" y="{y}" fill="{TEXT}">kaggle kernels status</text>'
                   f'<text x="306" y="{y}" fill="{color}">{state}</text></g>')
    bar_full = 316
    steps = [(0.6, BLUE, "Checks every 10 min"), (4.8, GREEN, "Notebook finished"),
             (5.6, GREEN, "Issue with the scores"), (7.4, BLUE, "Email to you")]
    xs = [120, 340, 560, 780]
    track = [f'<path d="M{xs[0]} 46H{xs[-1]}" stroke="{LINE}" stroke-width="3"/>']
    for i in range(3):
        t0, t1 = steps[i][0], steps[i + 1][0]
        track.append(f'<path d="M{xs[i]} 46H{xs[i]}" stroke="{GREEN}" stroke-width="3">'
                     f'<animate attributeName="d" dur="{cycle}s" repeatCount="indefinite" '
                     f'values="M{xs[i]} 46H{xs[i]};M{xs[i]} 46H{xs[i]};M{xs[i]} 46H{xs[i + 1]};M{xs[i]} 46H{xs[i + 1]};M{xs[i]} 46H{xs[i]}" '
                     f'keyTimes="0;{t0 / cycle:.4f};{t1 / cycle:.4f};0.97;1"/></path>')
    for i, ((t, color, label), x) in enumerate(zip(steps, xs, strict=True)):
        track.append(f'<circle cx="{x}" cy="46" r="15" fill="{BG}" stroke="{LINE}" stroke-width="2"/>'
                     f'<g opacity="0">{show(cycle, t)}<circle cx="{x}" cy="46" r="15" fill="{color}"/>'
                     f'<circle cx="{x}" cy="46" r="15" fill="none" stroke="{color}" stroke-width="2">'
                     f'<animate attributeName="r" values="15;24" dur="1.4s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values=".7;0" dur="1.4s" repeatCount="indefinite"/></circle></g>'
                     f'<text x="{x}" y="51" text-anchor="middle" class="h" fill="{TEXT}">{i + 1}</text>'
                     f'<text x="{x}" y="84" text-anchor="middle" class="s" fill="{TEXT}">{label}</text>')
    tracker = "".join(track)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Simulation: GitHub Actions checks the Kaggle notebook every 10 minutes. It is running three times, then complete. An issue is opened with the scores, GitHub sends an email and the schedule turns itself off.">
<style>text{{font-family:{MONO};font-size:14px}} .h{{font-family:{SANS};font-size:15px;font-weight:600}} .s{{font-family:{SANS};font-size:13px}}</style>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{BG}" stroke="{LINE}"/>
{tracker}
<g transform="translate(0 96)">
<rect x="24" y="24" width="400" height="300" rx="10" fill="{PANEL}" stroke="{LINE}"/>
<circle cx="46" cy="50" r="7" fill="none" stroke="{BLUE}" stroke-width="2"/>
<path d="M46 45v5l3 2" stroke="{BLUE}" stroke-width="2" fill="none" stroke-linecap="round"><animateTransform attributeName="transform" type="rotate" values="0 46 50;360 46 50" dur="2s" repeatCount="indefinite"/></path>
<text x="62" y="55" class="h" fill="{TEXT}">GitHub Actions · every 10 minutes</text>
<text x="44" y="94" class="s" fill="{MUTED}">your private copy asks Kaggle for the status</text>
{''.join(log)}
<text x="44" y="290" class="s" fill="{MUTED}">Kaggle notebook: you/my-training</text>
<rect x="44" y="300" width="{bar_full}" height="8" rx="4" fill="{LINE}"/>
<rect x="44" y="300" height="8" rx="4" fill="{GREEN}" width="0"><animate attributeName="width" dur="{cycle}s" repeatCount="indefinite" values="0;{bar_full};{bar_full};0" keyTimes="0;{4.8 / cycle:.4f};0.97;1"/></rect>

<path d="M432 174h32" stroke="{LINE}" stroke-width="2"/><path d="M458 168l8 6-8 6" fill="none" stroke="{LINE}" stroke-width="2"/>
<circle r="5" cy="174" fill="{GREEN}" opacity="0">{show(cycle, 4.9, 5.7, 0.1)}<animate attributeName="cx" dur="{cycle}s" repeatCount="indefinite" values="430;430;470;470" keyTimes="0;{4.9 / cycle:.4f};{5.6 / cycle:.4f};1"/></circle>

<g opacity="0">{show(cycle, 5.6)}
<rect x="476" y="24" width="400" height="184" rx="10" fill="{PANEL}" stroke="{GREEN}"/>
<circle cx="500" cy="52" r="8" fill="none" stroke="{GREEN}" stroke-width="2"/><circle cx="500" cy="52" r="2.5" fill="{GREEN}"/>
<text x="516" y="57" class="h" fill="{TEXT}">Issue #1 opened in you/kaggle-notify</text>
<text x="496" y="88" class="s" fill="{TEXT}">Kaggle: you/my-training finished (complete)</text>
<text x="496" y="114" class="s" fill="{BLUE}">@you <tspan fill="{MUTED}">the notebook has finished.</tspan></text>
<rect x="496" y="126" width="360" height="66" rx="6" fill="{BG}" stroke="{LINE}"/>
<text x="508" y="146" fill="{TEXT}" style="font-size:12.5px">fold 0: AUC 0.83721</text>
<text x="508" y="164" fill="{TEXT}" style="font-size:12.5px">OOF AUC 0.83764</text>
<text x="508" y="182" fill="{GREEN}" style="font-size:12.5px">DONE</text>
</g>

<g opacity="0">{show(cycle, 7.4)}
<rect x="476" y="224" width="400" height="100" rx="10" fill="{PANEL}" stroke="{BLUE}"/>
<rect x="496" y="246" width="30" height="22" rx="3" fill="none" stroke="{BLUE}" stroke-width="2"/><path d="M497 248l14 10 14-10" fill="none" stroke="{BLUE}" stroke-width="2"/>
<text x="540" y="262" class="h" fill="{TEXT}">New email from GitHub</text>
<text x="496" y="292" class="s" fill="{MUTED}">[you/kaggle-notify] Kaggle: you/my-training</text>
<text x="496" y="310" class="s" fill="{MUTED}">finished (complete)</text>
</g>

<g opacity="0">{show(cycle, 9.0)}
<rect x="24" y="344" width="852" height="44" rx="10" fill="{PANEL}" stroke="{LINE}"/>
<circle cx="48" cy="366" r="6" fill="{MUTED}"/>
<text x="64" y="371" class="s" fill="{TEXT}">Every notebook is reported: the schedule turns itself off. No minutes wasted.</text>
</g>
</g>
<text x="{w / 2}" y="528" text-anchor="middle" class="s" fill="{MUTED}">Your computer can be off the whole time: everything runs on GitHub's servers.</text>
</svg>"""


if __name__ == "__main__":
    for name, svg in (("setup.svg", setup_svg()), ("flow.svg", flow_svg())):
        (HERE / name).write_text(svg, encoding="utf-8")
        print(name, f"{len(svg.encode()) / 1024:.1f} KB")
