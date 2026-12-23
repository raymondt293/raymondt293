"""Draws stats.png: the character stats window with the past year of contributions.

Reads the calendar with the gh CLI, so it needs GH_TOKEN (or a local gh login), Pillow and numpy.
"""
import json, subprocess
from datetime import date
from itertools import groupby
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from draw import big, blit, box, character, scene

USER = "raymondt293"
QUERY = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  totalContributions weeks { contributionDays { date weekday contributionCount contributionLevel } } } } } }"""
LINE, PANEL, FIELD, BAR = (20, 16, 34), (34, 30, 54), (52, 46, 80), (84, 74, 122)
TEXT, LABEL = (240, 236, 248), (255, 164, 201)
LEVEL = {"NONE": FIELD, "FIRST_QUARTILE": (126, 48, 96), "SECOND_QUARTILE": (196, 66, 126),
         "THIRD_QUARTILE": (244, 122, 172), "FOURTH_QUARTILE": (255, 214, 230)}
FONT = ImageFont.load_default_imagefont()    # bitmap font bundled with Pillow, so it also works in CI

def calendar():
    out = subprocess.run(["gh", "api", "graphql", "-f", "query="+QUERY, "-f", "login="+USER], check=True, capture_output=True, text=True).stdout
    return json.loads(out)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
def longest_streak(counts):
    return max((sum(1 for _ in g) for active, g in groupby(counts, key=bool) if active), default=0)
def write(a, x, y, t, c, right=False):
    w = int(FONT.getlength(t)); im = Image.new("1", (w, 12)); ImageDraw.Draw(im).text((0, 0), t, fill=1, font=FONT)
    ys, xs = np.nonzero(np.asarray(im)); a[ys+y, xs+x-(w if right else 0)] = c

def window(cal):
    weeks = cal["weeks"][-53:]; days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    best = max(days, key=lambda d: d["contributionCount"]); on = date.fromisoformat(best["date"])
    a = np.zeros((152, 426, 3), np.uint8); a[:] = LINE; box(a, 1, 1, 424, 150, PANEL); box(a, 1, 1, 424, 13, BAR)
    write(a, 7, 2, "Character stats", TEXT)
    for x, c in ((400, (120, 220, 120)), (407, (255, 214, 48)), (414, (255, 110, 110))): box(a, x, 5, x+3, 8, c)
    face = scene(128, 128).copy(); blit(face, character())
    box(a, 7, 19, 68, 80, LINE); a[20:80, 8:68] = face[14:74, 34:94]
    for y, k, v in ((19, "Name", "Raymond Tran"), (42, "Class", "Software engineer"), (65, "Guild", "Kyberis")):
        box(a, 76, y, 228, y+15, FIELD); write(a, 81, y+2, k, LABEL); write(a, 118, y+2, v, TEXT)
    box(a, 236, 19, 418, 80, FIELD)
    for i, (k, v) in enumerate((("Contributions, past year", f"{cal['totalContributions']:,}"), ("Active days", str(sum(d["contributionCount"] > 0 for d in days))),
                                ("Longest streak", f"{longest_streak([d['contributionCount'] for d in days])} days"), ("Best day", f"{best['contributionCount']} on {on:%b} {on.day}"))):
        write(a, 241, 21+15*i, k, LABEL); write(a, 414, 21+15*i, v, TEXT, right=True)
    X, Y = 34, 97
    for row, t in ((1, "Mon"), (3, "Wed"), (5, "Fri")): write(a, 10, Y-2+7*row, t, LABEL)
    months = [w["contributionDays"][0]["date"][:7] for w in weeks]; starts = [i for i in range(len(weeks)) if i == 0 or months[i] != months[i-1]]
    for i, nxt in zip(starts, starts[1:]+[len(weeks)+1]):
        if nxt-i > 2: write(a, X+7*i, Y-12, f"{date.fromisoformat(months[i]+'-01'):%b}", LABEL)
    for i, w in enumerate(weeks):
        for d in w["contributionDays"]:
            x, y = X+7*i, Y+7*d["weekday"]; box(a, x, y, x+5, y+5, LEVEL[d["contributionLevel"]])
    return a

if __name__ == "__main__":
    assert longest_streak([0, 1, 2, 0, 3]) == 2 and longest_streak([0]) == 0
    big(window(calendar()), 3).save(Path(__file__).parent.parent/"stats.png", optimize=True)
