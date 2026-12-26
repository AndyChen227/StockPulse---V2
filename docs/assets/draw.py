"""Draws every illustration in this folder, once in English and once in Chinese.

Run from anywhere:  python docs/assets/draw.py
Needs only the Python standard library.
"""
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

INK, SOFT, LINE, PANEL = "#1F2A44", "#5B6780", "#C9D3E3", "#F6F9FE"
BLUE, GREEN, ORANGE, RED, STEEL = "#2F80ED", "#27AE60", "#F2994A", "#E5484D", "#AEB9CB"
FONT = "'Segoe UI',Roboto,'Helvetica Neue',Arial,'PingFang SC','Microsoft YaHei','Noto Sans CJK SC',sans-serif"


# ---------------------------------------------------------------- basic shapes

def text(x, y, s, size=18, color=INK, anchor="middle", bold=False):
    weight = ' font-weight="700"' if bold else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{weight}>{s}</text>'


def label(x, y, title, note, anchor="middle", color=INK):
    return text(x, y, title, 19, color, anchor, True) + text(x, y + 23, note, 16, SOFT, anchor)


def rect(x, y, w, h, fill, r=6, stroke="none", sw=2, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def circle(x, y, r, fill="none", stroke="none", sw=2, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def line(x1, y1, x2, y2, color=SOFT, sw=2, extra=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" {extra}/>'


def path(d, color=INK, sw=3, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def tick(x, y, s=1.0, color=GREEN):
    return circle(x, y, 13 * s, color) + path(f"M{x-6*s} {y} l{4.5*s} {5*s} l{8*s} {-9*s}", "#fff", 3 * s)


def cross(x, y, s=1.0, color=RED):
    return circle(x, y, 13 * s, color) + path(f"M{x-5*s} {y-5*s} l{10*s} {10*s} M{x+5*s} {y-5*s} l{-10*s} {10*s}", "#fff", 3 * s)


def arrow(x1, y1, x2, y2, color, sw=6):
    a = math.atan2(y2 - y1, x2 - x1)
    h = sw * 2.4
    bx, by = x2 - h * math.cos(a), y2 - h * math.sin(a)
    px, py = h * 0.7 * math.sin(a), -h * 0.7 * math.cos(a)
    head = f'<polygon points="{x2:.1f},{y2:.1f} {bx+px:.1f},{by+py:.1f} {bx-px:.1f},{by-py:.1f}" fill="{color}"/>'
    return line(x1, y1, f"{bx:.1f}", f"{by:.1f}", color, sw) + head


def save(name, lang, w, h, title, body, panel=True):
    bg = rect(1, 1, w - 2, h - 2, PANEL, 18, LINE, 2) if panel else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
           f'font-family="{FONT}"><title>{title}</title>{bg}{body}</svg>\n')
    out = HERE / (f"{name}.{lang}.svg" if lang else f"{name}.svg")
    out.write_text(svg, encoding="utf-8", newline="\n")
    print("wrote", out.name)


def progress(lang, title, stops, here, say):
    """A road of milestones. Each stop is (line 1, line 2, "done" | "doing" | "todo")."""
    gap = 840 / (len(stops) - 1)
    b = rect(30, 98, 940, 44, "#46536E", 22) + line(56, 120, 944, 120, "#fff", 3, 'stroke-dasharray="16 14" opacity="0.55"')
    for i, (one, two, state) in enumerate(stops):
        x = round(80 + i * gap, 1)
        color = {"done": GREEN, "doing": ORANGE, "todo": LINE}[state]
        b += circle(x, 120, 31, PANEL) + circle(x, 120, 23, GREEN if state == "done" else "#fff", color, 7)
        if state == "done":
            b += path(f"M{x-10} 120 l7 8 l14 -16", "#fff", 5)
        elif state == "doing":
            b += "".join(circle(x + dx, 120, 3.5, ORANGE) for dx in (-10, 0, 10))
        ink = SOFT if state == "todo" else INK
        b += text(x, 178, one, 17, ink, bold=True) + text(x, 200, two, 17, ink, bold=True)
    x = round(80 + here * gap, 1)
    b += line(x, 82, x, 30, INK, 4) + path(f"M{x} 30 l34 11 l-34 11 z", ORANGE, 2, ORANGE)
    left = here > len(stops) / 2
    b += text(x - 16 if left else x + 46, 56, say, 20, INK, "end" if left else "start", True)
    save("progress", lang, 1000, 226, title, b)


def folder(name, color, inner):
    b = path("M30 52 q0 -14 14 -14 h52 l16 18 h84 q14 0 14 14 v84 q0 14 -14 14 h-152 q-14 0 -14 -14 z", color, 0, color)
    save(f"folder-{name}", "", 240, 190, name, b + rect(30, 70, 180, 98, "#fff", 14, color, 5) + inner, panel=False)




# ---------------------------------------------------------------- pictures

def pipeline(lang):
    t = {"en": dict(title="From posts to an answer in five steps", s=[("1  Collect", ["at most", "5 posts"]), ("2  Check", ["remove", "duplicates"]), ("3  Understand", ["AI judges mood", "and topic"]), ("4  Compare", ["with the last", "4 weeks"]), ("5  Tell me", ["web page", "and email"])],
                    n="Runs by itself twice every weekday"),
         "zh": dict(title="从帖子到答案的五个步骤", s=[("1  收集", ["最多", "5 条帖子"]), ("2  检查", ["去掉", "重复内容"]), ("3  理解", ["AI 判断情绪", "和话题"]), ("4  比较", ["和最近", "4 周对比"]), ("5  告诉我", ["网页", "和邮件"])],
                    n="每个工作日自动运行两次")}[lang]
    icons = [
        path("M-26 -18 h52 q6 0 6 6 v24 q0 6 -6 6 h-30 l-12 12 v-12 h-10 q-6 0 -6 -6 v-24 q0 -6 6 -6 z", BLUE, 4, "#DCE9FD") + line(-18, -6, 18, -6, BLUE, 4) + line(-18, 5, 6, 5, BLUE, 4),
        rect(-28, -20, 34, 42, "#fff", 4, STEEL, 4) + rect(-10, -14, 34, 42, "#fff", 4, "#16A3A3", 4) + tick(20, 22, 0.9),
        circle(0, 2, 30, "#EFE3FB", "#9B51E0", 4) + circle(-10, -5, 4, "#9B51E0") + circle(10, -5, 4, "#9B51E0") + path("M-13 10 q13 13 26 0", "#9B51E0", 4),
        "".join(rect(x, 26 - h, 11, h, c, 2) for x, h, c in ((-34, 18, STEEL), (-18, 24, STEEL), (-2, 16, STEEL), (14, 52, ORANGE))) + line(-38, 28, 34, 28, INK, 4),
        rect(-32, -20, 64, 44, "#E3F6EA", 5, GREEN, 4) + path("M-30 -17 L0 8 L30 -17", GREEN, 4)]
    colors = [BLUE, "#16A3A3", "#9B51E0", ORANGE, GREEN]
    b = ""
    for i, ((head, rows), icon, c) in enumerate(zip(t["s"], icons, colors)):
        x = 24 + i * 194
        b += rect(x, 28, 168, 196, "#fff", 14, c, 4) + f'<g transform="translate({x+84} 76)">{icon}</g>' + text(x + 84, 142, head, 19, c, bold=True)
        b += "".join(text(x + 84, 172 + 25 * k, r, 17) for k, r in enumerate(rows))
        if i < 4:
            b += arrow(x + 171, 126, x + 192, 126, INK, 4)
    b += text(500, 258, t["n"], 18, SOFT, bold=True)
    save("pipeline", lang, 1000, 280, t["title"], b)


def roads(lang):
    s = {"en": [("Version 1", "21 August"), ("Version 1.1", "2 September"), ("Correctness", "update"), ("Test with", "real posts"), ("Tune the", "limits")],
         "zh": [("第 1 版", "8 月 21 日"), ("1.1 版", "9 月 2 日"), ("正确性", "更新"), ("用真实帖子", "测试"), ("调整", "判断界限")]}[lang]
    progress(lang, {"en": "Progress of StockPulse", "zh": "StockPulse 的进度"}[lang], [(*a, b) for a, b in zip(s, ["done", "done", "doing", "todo", "todo"])], 2,
             {"en": "Here now: code finished, not live yet", "zh": "现在在这里：代码已完成，还没上线"}[lang])


def folders():
    folder("docs", BLUE, rect(62, 88, 52, 62, "#DCE9FD", 5) + rect(126, 88, 52, 62, "#DCE9FD", 5) + "".join(line(x, y, x + 32, y, BLUE, 4) for x in (72, 136) for y in (103, 118, 133)))
    folder("src", GREEN, path("M90 98 l-22 21 l22 21 M150 98 l22 21 l-22 21 M130 92 l-20 54", GREEN, 8))
    folder("deploy", "#16A3A3", path("M84 144 q-22 0 -22 -19 q0 -18 20 -19 q6 -20 30 -20 q24 0 30 20 q24 0 24 19 q0 19 -22 19 z", "#16A3A3", 5, "#D5F1F1") + arrow(120, 142, 120, 104, "#16A3A3", 6))
    folder("evaluations", ORANGE, circle(120, 119, 34, "#fff", ORANGE, 6) + circle(120, 119, 18, "#fff", ORANGE, 6) + circle(120, 119, 5, ORANGE))
    folder("tests", "#9B51E0", "".join(tick(76, y, 0.8, "#9B51E0") + line(98, y, 172, y, "#D9C2F3", 7) for y in (94, 119, 144)))
    folder("config", STEEL, "".join(line(64, y, 176, y, STEEL, 5) + circle(x, y, 9, "#fff", INK, 5) for x, y in ((96, 96), (146, 119), (112, 142))))


if __name__ == "__main__":
    for language in ("en", "zh"):
        pipeline(language)
        roads(language)
    folders()
