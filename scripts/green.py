"""Draws the contribution squares from GitHub's own calendar."""
import json
import os
import urllib.request

USER = os.environ["GITHUB_REPOSITORY_OWNER"]
QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
weeks{contributionDays{weekday contributionLevel}}}}}}"""
req = urllib.request.Request(
    "https://api.github.com/graphql",
    json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
    {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile"},
)
weeks = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
LEVEL = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
COLOURS = {
    "dark": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
    "light": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
}
days = [(x, d["weekday"], LEVEL.index(d["contributionLevel"])) for x, w in enumerate(weeks) for d in w["contributionDays"]]
if sum(level > 0 for *_, level in days) < 50:
    raise SystemExit("Too few active days returned, keeping the previous image.")
step = 840 / len(weeks)
size = step * 0.8
for theme, colour in COLOURS.items():
    squares = "".join(
        f'<rect x="{x * step:.1f}" y="{y * step:.1f}" width="{size:.1f}" height="{size:.1f}" rx="2.5" fill="{colour[level]}"/>'
        for x, y, level in days
    )
    height = 7 * step - step * 0.2
    with open(f"assets/green-{theme}.svg", "w", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height:.0f}" viewBox="0 0 840 {height:.1f}" role="img" aria-label="Contributions over the last year">{squares}</svg>')
