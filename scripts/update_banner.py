#!/usr/bin/env python3
"""Draws the two profile banners from the public contribution calendar.

Needs only Python and a signed-in `gh`. Writes nothing if the numbers cannot be read.
"""
import base64, datetime, json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOLD, WHITE, GRAY = "#f2c46d", "#f4f4f5", "#a3a7ab"
SHADES = dict(NONE="#26282b", FIRST_QUARTILE="#4a4d52", SECOND_QUARTILE="#777b80",
              THIRD_QUARTILE="#aeb1b5", FOURTH_QUARTILE=WHITE)
QUERY = ('{user(login:"rgenzon"){contributionsCollection{contributionCalendar{totalContributions '
         'weeks{contributionDays{date contributionLevel}}}}}}')


def calendar():
    out = subprocess.run(["gh", "api", "graphql", "-f", "query=" + QUERY],
                         capture_output=True, text=True, timeout=60, check=True).stdout
    data = json.loads(out)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    if data["totalContributions"] < 1 or len(data["weeks"]) < 52:
        sys.exit("The contribution calendar looks incomplete, so the banners were left alone.")
    return data


def grid(weeks, x, y, width):
    cell = width / (len(weeks) - 0.2)
    size = cell * 0.8
    squares = []
    for i, week in enumerate(weeks):
        for day in week["contributionDays"]:
            row = datetime.date.fromisoformat(day["date"]).isoweekday() % 7
            squares.append(f'<rect x="{x + i * cell:.1f}" y="{y + row * cell:.1f}" width="{size:.1f}" '
                           f'height="{size:.1f}" rx="{cell * 0.2:.1f}" fill="{SHADES[day["contributionLevel"]]}"/>')
    return "".join(squares)


def text(x, y, size, fill, words, spacing=-0.01):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" letter-spacing="{size * spacing:.2f}">{words}</text>'


def svg(width, height, label, body):
    font = base64.b64encode((ROOT / "scripts/banner-font.woff2").read_bytes()).decode()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            f'role="img" aria-label="{label}"><style>@font-face{{font-family:R;src:url(data:font/woff2;base64,{font})}}'
            f'text{{font-family:R,system-ui,sans-serif}}</style><rect x="1.5" y="1.5" width="{width - 3}" height="{height - 3}" '
            f'rx="37" fill="#17181a" stroke="#303235" stroke-width="3"/>{body}</svg>\n')


def main():
    data = calendar()
    count = f'<tspan fill="{GOLD}">{data["totalContributions"]:,}</tspan> contributions this past year'
    label = "Making software better. I started building so my agency clients and our family businesses could have better software."
    portrait = (ROOT / "scripts/portrait.svgfrag").read_text()
    place = lambda x, y, scale: f'<g transform="translate({x} {y}) scale({scale})">{portrait}</g>'
    wide = (place(1000, 52, 0.56) + text(84, 178, 98, WHITE, "Making software better.", -0.045)
            + text(88, 260, 37, GRAY, "I started building so my agency clients and our")
            + text(88, 309, 37, GRAY, "family businesses could have better software.")
            + text(88, 456, 32, GRAY, count) + grid(data["weeks"], 88, 492, 1424))
    phone = (place(300, 432, 0.5) + text(50, 130, 94, WHITE, "Making", -0.045)
             + text(50, 226, 94, WHITE, "software better.", -0.045)
             + text(52, 304, 37, GRAY, "I started building so my agency clients")
             + text(52, 353, 37, GRAY, "and our family businesses could have")
             + text(52, 402, 37, GRAY, "better software.")
             + text(50, 700, 78, GOLD, f'{data["totalContributions"]:,}', -0.04)
             + text(52, 750, 34, GRAY, "contributions") + text(52, 794, 34, GRAY, "this past year")
             + grid(data["weeks"][-26:], 52, 826, 696))
    (ROOT / "assets/banner.svg").write_text(svg(1600, 762, label, wide))
    (ROOT / "assets/banner-phone.svg").write_text(svg(800, 1066, label, phone))
    print(f'{data["totalContributions"]:,} contributions drawn')


if __name__ == "__main__":
    main()
