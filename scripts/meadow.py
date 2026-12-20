"""Draw the line-art meadow at the foot of the approach arch.

Writes src/cabinet/templates/meadow.svg, which index.html includes inline. Run from the
repository root after changing the drawing:

    uv run python scripts/meadow.py

The page's CSS styles the drawing by class (`.meadow .st`, `.lf`, `.vn`, `.fl`, `.fc`) and
colours it with currentColor, so the file holds shapes only. Stroke widths are SVG attributes,
never `style`, because the CSP (style-src 'self') blocks inline styles.
"""

import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src/cabinet/templates/meadow.svg"

Point = tuple[float, float]
Curve = tuple[Point, Point, Point, Point]

# The meadow was first drawn after two other mock-ups from the same seed. Skipping their
# 78 draws keeps the leaves exactly as approved in pull request #7.
SEED, SKIPPED_DRAWS = 7, 78


def cubic(p: Curve, t: float) -> tuple[float, float, float]:
    """Point and tangent angle (degrees) at t on a cubic Bézier curve."""
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p
    u = 1 - t
    x = u**3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t**3 * x3
    y = u**3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t**3 * y3
    dx = 3 * u * u * (x1 - x0) + 6 * u * t * (x2 - x1) + 3 * t * t * (x3 - x2)
    dy = 3 * u * u * (y1 - y0) + 6 * u * t * (y2 - y1) + 3 * t * t * (y3 - y2)
    return x, y, math.degrees(math.atan2(dy, dx))


def leaf(x: float, y: float, ang: float, length: float, w: float) -> str:
    """An almond leaf with a midrib, its base at (x, y), pointing at angle ang."""
    n = length
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">'
        f'<path class="lf" d="M0 0C{n * 0.25:.1f} {-w:.1f} {n * 0.68:.1f} {-w * 0.92:.1f} {n:.1f} 0'
        f'C{n * 0.68:.1f} {w * 0.92:.1f} {n * 0.25:.1f} {w:.1f} 0 0Z"/>'
        f'<path class="vn" d="M{n * 0.06:.1f} 0Q{n * 0.5:.1f} {-w * 0.15:.1f} {n * 0.86:.1f} 0"/></g>'
    )


def flower(x: float, y: float, r: float, n: int, ang: float) -> str:
    """A chamomile-like head: n petals around a filled centre."""
    petals = "".join(
        f'<ellipse cx="0" cy="{-r * 0.98:.1f}" rx="{r * 0.3:.1f}" ry="{r * 0.6:.1f}" '
        f'transform="rotate({ang + i * 360 / n:.1f})"/>'
        for i in range(n)
    )
    return (
        f'<g class="fl" transform="translate({x:.1f} {y:.1f})">{petals}'
        f'<circle class="fc" r="{r * 0.42:.1f}"/></g>'
    )


def bud(x: float, y: float, ang: float, s: float) -> str:
    """A closed bud at the tip of a stem."""
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">'
        f'<path class="lf" d="M0 0C{s * 0.3:.1f} {-s * 0.45:.1f} {s * 0.85:.1f} {-s * 0.4:.1f} '
        f'{s:.1f} 0C{s * 0.85:.1f} {s * 0.4:.1f} {s * 0.3:.1f} {s * 0.45:.1f} 0 0Z"/></g>'
    )


def stem(
    rng: random.Random, p: Curve, n: int, l0: float, l1: float, wr: float, side: int
) -> list[str]:
    """A stem along p with n alternate leaves, shrinking from l0 at the base to l1 at the tip."""
    start, end, spread, sw = 0.2, 0.88, 48, 1.4
    out = [
        (
            f'<path class="st" stroke-width="{sw}" d="M{p[0][0]} {p[0][1]}'
            f'C{p[1][0]} {p[1][1]} {p[2][0]} {p[2][1]} {p[3][0]} {p[3][1]}"/>'
        )
    ]
    for i in range(n):
        t = start + (end - start) * (i / max(n - 1, 1))
        x, y, th = cubic(p, t)
        length = (l0 + (l1 - l0) * i / max(n - 1, 1)) * rng.uniform(0.9, 1.08)
        ang = th + side * (-1) ** i * (spread + rng.uniform(-8, 8))
        out.append(leaf(x, y, ang, length, length * wr))
    return out


# Each sprig: stem curve, leaf count, leaf length at base and tip, leaf width ratio,
# and the flower at its tip (x, y, radius), or None for a bud.
SPRIGS: list[
    tuple[Curve, int, float, float, float, tuple[float, float, float] | None]
] = [
    (((48, 180), (44, 130), (30, 90), (36, 52)), 5, 28, 16, 0.36, (36, 46, 11)),
    (((118, 180), (112, 120), (136, 70), (128, 22)), 6, 30, 16, 0.34, (128, 16, 13)),
    (((168, 180), (170, 150), (176, 110), (182, 78)), 4, 30, 18, 0.18, None),
    (((222, 180), (226, 130), (246, 80), (258, 42)), 5, 28, 16, 0.36, (258, 36, 12)),
    (((272, 180), (276, 160), (284, 130), (292, 104)), 3, 24, 16, 0.36, (292, 100, 9)),
]
# Grass blades: base x and height.
BLADES = [(80, 40), (92, 26), (150, 34), (196, 44), (206, 30), (246, 24)]


def meadow() -> str:
    rng = random.Random(SEED)
    for _ in range(SKIPPED_DRAWS):
        rng.random()
    parts: list[str] = []
    for p, n, l0, l1, wr, head in SPRIGS:
        parts += stem(rng, p, n, l0, l1, wr, side=rng.choice((1, -1)))
        if head:
            parts.append(flower(*head, n=11, ang=rng.uniform(0, 30)))
        else:
            parts.append(bud(p[3][0], p[3][1], -80, 14))
    for x, h in BLADES:
        parts.append(
            f'<path class="st" stroke-width="1.1" d="M{x} 180Q{x + 3} {180 - h * 0.6} {x + 10} {180 - h}"/>'
        )
    # The viewBox starts at y = -8 so the tallest flower's petals are not clipped.
    return (
        "{# Decorative line-art meadow at the foot of the approach arch. "
        "Generated by scripts/meadow.py: edit the script, not this file. #}\n"
        f'<svg class="meadow" viewBox="0 -8 320 188" aria-hidden="true" focusable="false">{"".join(parts)}</svg>\n'
    )


if __name__ == "__main__":
    OUT.write_text(meadow(), encoding="utf-8")
    print(f"wrote {OUT}")
