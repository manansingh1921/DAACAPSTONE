"""
Renders real program output into PNG 'screenshots' for the report.
Student : Manan | Roll No : 2501410079 | B.Tech CSE (Cyber Security)
"""
import os
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "screenshots")
os.makedirs(OUT, exist_ok=True)
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 15)


def run(args):
    r = subprocess.run([sys.executable] + args, cwd=HERE, capture_output=True, text=True)
    return r.stdout + r.stderr


def render(text, name, title, wrap=125):
    lines = []
    for ln in text.rstrip().split("\n"):
        lines.extend(textwrap.wrap(ln, wrap, subsequent_indent="    ", replace_whitespace=False,
                                   drop_whitespace=False) or [""])
    lw, lh = FONT.getbbox("M")[2], 21
    w = lw * max(len(l) for l in lines) + 40
    h = lh * len(lines) + 70
    img = Image.new("RGB", (w, h), "#1e1e2e")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 32], fill="#313244")
    for i, c in enumerate(["#f38ba8", "#f9e2af", "#a6e3a1"]):
        d.ellipse([12 + i * 22, 10, 24 + i * 22, 22], fill=c)
    d.text((90, 7), title, font=FONT, fill="#cdd6f4")
    for i, l in enumerate(lines):
        d.text((20, 44 + i * lh), l, font=FONT, fill="#cdd6f4")
    img.save(os.path.join(OUT, name))


def between(text, start, end=None):
    a = text.index(start)
    b = text.index(end, a) if end else len(text)
    return text[a:b]


small = run(["main.py"])
render(small[:small.index("=== PHASE 2b")], "01_small_banner_sorted.png", "python main.py   (part 1: input + merge sort)")
render(between(small, "=== PHASE 2b", "=== PHASE 2c"), "02_small_dp_table.png", "python main.py   (part 2: knapsack DP table)", wrap=140)
render(between(small, "=== PHASE 2c", "=== PHASE 3b"), "03_small_packing_matrix.png", "python main.py   (part 3: packing plan + Dijkstra matrix)")
render(between(small, "=== PHASE 3b"), "04_small_route.png", "python main.py   (part 4: shortest paths, NN route, runtimes)")

large = run(["main.py", "--dataset", "large", "--plot", "results/route_large.png"])
render(large[:large.index("=== PHASE 2c")][-1800:] if False else between(large, "MINI", "=== PHASE 2a") + "\n" + between(large, "=== PHASE 2c", "=== PHASE 3a").split("\n\n")[0],
       "05_large_summary.png", "python main.py --dataset large   (summary)")
render(between(large, "=== PHASE 3c"), "06_large_route.png", "python main.py --dataset large   (route + deadline check)", wrap=140)
run(["main.py", "--plot", "results/route_small.png"])
render(run(["test_courier.py", "-v"]), "07_unit_tests.png", "python test_courier.py -v")
render(open(os.path.join(HERE, "results", "benchmark_output.txt")).read(), "08_benchmark_output.png", "python benchmark.py", wrap=140)
print(sorted(os.listdir(OUT)))
