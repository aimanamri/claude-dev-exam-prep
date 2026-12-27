"""Make the README header and divider (hero.gif, hero.png, divider.gif) with Pixelbolt.

This script writes Pixelbolt recipes to a temporary folder, and Pixelbolt draws them.
The colors are the same as in the app icon (quiz-site/og/icon.pixel.json).

Needs Node.js 20+ and a copy of https://github.com/skulitom/Pixelbolt:
    python3 assets/make_art.py ~/Desktop/Pixelbolt
"""

import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parent
SCALE = 5  # 256 px recipe -> 1280 px image
W, H = 256, 64  # 256 px is the Pixelbolt limit for an animation

PALETTE = {
    "n": "#102A43",  # background
    "N": "#1B3A57",  # dots and empty cells
    "k": "#0A1B2C",  # outlines
    "t": "#007FA3",
    "h": "#1A93B5",
    "d": "#00678A",
    "w": "#FFFFFF",
    "m": "#9FB9CF",
    "a": "#FFB81C",
    "l": "#84BD00",
    "c": "#D97757",
    "C": "#F3AA8A",
}
SYMBOLS = {
    "tick": [".....l", "....ll", "l..ll.", "llll..", ".ll..."],
    "crab-a": [
        "cc..........cc",
        "cc..........cc",
        ".CCCCCCCCCCCC.",
        ".cckkcccckkcc.",
        ".cccccccccccc.",
        "..cccccccccc..",
        "..c.c....c.c..",
    ],
    "crab-b": [
        ".cc........cc.",
        ".cc........cc.",
        ".CCCCCCCCCCCC.",
        ".cckkcccckkcc.",
        ".cccccccccccc.",
        "..cccccccccc..",
        ".c..c....c..c.",
    ],
}

CX, CY = 30, 32  # center of the stopwatch
BADGES = ((8, "FOUNDATIONS"), (23, "PROFESSIONAL"))  # (y, text)
BADGE_X = 163
CELLS = 40  # one cell for each question of a mock exam
WALK, CLEAR = 36, 8  # frames


def rect(x: int, y: int, w: int, h: int, color: str) -> dict:
    """Return a filled rectangle."""
    return {"op": "rect", "x": x, "y": y, "w": w, "h": h, "color": color, "filled": True}


def disc(radius: int, color: str) -> dict:
    """Return a filled circle on the center of the stopwatch."""
    size = 2 * radius + 1
    return {"op": "ellipse", "x": CX - radius, "y": CY - radius, "w": size, "h": size, "color": color, "filled": True}


def text(x: int, y: int, value: str, color: str, scale: int = 1) -> dict:
    """Return text in the Pixelbolt font. Capitals are 7 px high at scale 1."""
    return {"op": "text", "x": x, "y": y, "text": value, "color": color, "scale": scale}


def pie(start: float, end: float, radius: int = 14) -> dict:
    """Return a wedge of the dial. 0 is 12 o'clock, 1 is one full turn clockwise."""
    span = range(-radius, radius + 1)
    rows = [
        "".join(
            "a" if x * x + y * y <= (radius + 0.3) ** 2 and start <= (math.atan2(x, -y) / math.tau) % 1 < end else "."
            for x in span
        )
        for y in span
    ]
    return {"op": "grid", "x": CX - radius, "y": CY - radius, "rows": rows}


def hero_base() -> list[dict]:
    """Return the parts of the header that do not move."""
    ops = [rect(0, 0, W, H, "n")]
    ops += [{"op": "grid", "x": 0, "y": y, "rows": [("N" + "." * 7) * (W // 8)]} for y in range(4, 56, 8)]
    ops += [rect(CX - 3, 6, 7, 3, "h"), rect(CX - 1, 9, 3, 4, "d")]
    ops += [{"op": "grid", "x": CX + 12, "y": 12, "rows": [".hh.", "hhhh", ".ddh", "..d."]}]
    ops += [disc(18, "k"), disc(17, "t"), disc(14, "w")]
    ops += [text(59, 10, "CCDV", "d", 4), text(58, 8, "CCDV", "w", 4)]
    ops += [text(58, 42, "Claude Certified Developer prep", "m")]
    for y, label in BADGES:
        ops += [rect(BADGE_X, y, 86, 12, "t"), rect(BADGE_X, y, 86, 1, "h"), rect(BADGE_X, y + 11, 86, 1, "d")]
        ops += [rect(BADGE_X + 3, y + 3, 6, 6, "w"), text(BADGE_X + 13, y + 2, label, "w")]
    return ops + [rect(8 + 6 * i, 58, 4, 3, "N") for i in range(CELLS)]


def hero_ops(start: float, end: float, cells: range, ticks: int, crab: tuple[str, int] | None = None) -> list[dict]:
    """Return the parts of one header frame that move: dial, cells, ticks and crab."""
    ops = [pie(start, end)] if end > start else []
    ops += [rect(CX, CY - 13, 1, 2, "k"), rect(CX, CY + 12, 1, 2, "k")]
    ops += [rect(CX - 13, CY, 2, 1, "k"), rect(CX + 12, CY, 2, 1, "k")]
    turn = math.tau * (start or end)
    tip_x, tip_y = CX + round(11 * math.sin(turn)), CY - round(11 * math.cos(turn))
    ops += [{"op": "line", "x": CX, "y": CY, "x2": tip_x, "y2": tip_y, "color": "k"}]
    ops += [rect(CX - 1, CY - 1, 3, 3, "k"), rect(CX, CY, 1, 1, "l")]
    ops += [rect(8 + 6 * i, 58, 4, 3, "a" if i % 5 == 4 else "h") for i in cells]
    ops += [{"op": "stamp", "symbol": "tick", "x": BADGE_X + 4, "y": y + 3} for y, _ in BADGES[:ticks]]
    if crab:
        ops.append({"op": "stamp", "symbol": crab[0], "x": crab[1], "y": 51})
    return ops


def hero() -> dict:
    """Return the header recipe: the crab answers 40 questions while the timer runs, then all clears."""
    frames = [{"name": "base", "ops": hero_base()}]

    def add(name: str, duration: int, ops: list[dict]) -> None:
        frames.append({"name": name, "duration": duration, "from": "base", "ops": ops})

    for t in range(WALK):
        done = t / (WALK - 1)
        x = round((W + 14) * done) - 14
        cells = range(max(0, min(CELLS, (x - 4) // 6 + 1)))
        add(f"walk-{t + 1}", 90, hero_ops(0, done, cells, (done >= 0.5) + (done >= 1), ("crab-" + "ab"[t // 2 % 2], x)))
    add("hold", 1100, hero_ops(0, 1, range(CELLS), 2))
    for t in range(1, CLEAR):
        cells = range(round(CELLS * t / CLEAR), CELLS)
        add(f"clear-{t}", 70, hero_ops(t / CLEAR, 1, cells, 2 if t < 4 else 1 if t < 7 else 0))
    return recipe("hero", H, frames, [f["name"] for f in frames[1:]])


def divider() -> dict:
    """Return the divider recipe: lights that move to the right."""
    lights = {0: "a", 7: "h", 6: "d"}
    frames = [
        {
            "name": f"step-{t + 1}",
            "duration": 110,
            "ops": [rect(0, 0, W, 7, "n")]
            + [rect(8 * k + 2, 2, 4, 3, lights.get((k - t) % 8, "N")) for k in range(W // 8)],
        }
        for t in range(8)
    ]
    return recipe("divider", 7, frames, [f["name"] for f in frames])


def recipe(name: str, height: int, frames: list[dict], play: list[str]) -> dict:
    """Return a Pixelbolt recipe with one animation that has the same name."""
    return {
        "version": 1,
        "name": name,
        "width": W,
        "height": height,
        "palette": PALETTE,
        "symbols": SYMBOLS,
        "frames": frames,
        "animations": {name: {"frames": play}},
    }


def main() -> None:
    """Draw the three images into the folder of this script."""
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 assets/make_art.py <Pixelbolt folder>")
    cli = Path(sys.argv[1]).expanduser() / "bin" / "pixelbolt.js"

    def pixelbolt(*args: str | Path) -> None:
        subprocess.run(["node", str(cli), *map(str, args)], check=True, stdout=subprocess.DEVNULL)

    with tempfile.TemporaryDirectory() as tmp:
        for project in (hero(), divider()):
            path = Path(tmp) / f"{project['name']}.pixel.json"
            path.write_text(json.dumps(project), encoding="utf-8")
            pixelbolt("gif", path, "--out", OUT / f"{project['name']}.gif", "--scale", str(SCALE), "--force")
        # One frame only: the sprite sheet of the full animation is too large for Pixelbolt at this scale.
        frame = next(f for f in hero()["frames"] if f["name"] == "walk-22")
        path = Path(tmp) / "still.pixel.json"
        still = recipe("still", H, [{"name": "still", "ops": hero_base() + frame["ops"]}], ["still"])
        path.write_text(json.dumps(still), encoding="utf-8")
        pixelbolt("render", path, "--out", Path(tmp) / "still", "--scale", str(SCALE))
        (OUT / "hero.png").write_bytes((Path(tmp) / "still" / "frames" / "still.png").read_bytes())
    print("Wrote hero.gif, hero.png and divider.gif")


if __name__ == "__main__":
    main()
