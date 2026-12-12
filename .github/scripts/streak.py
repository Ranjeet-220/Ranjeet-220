"""Build the public profile card from GitHub's daily contribution counts."""
import json
import subprocess
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

DAY = timedelta(days=1)
JOINED = date(2025, 9, 21)
QUERY = """
query($from: DateTime!, $to: DateTime!) {
  user(login: "Ranjeet-220") {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""


def calendar(today):
    counts = {}
    for year in range(JOINED.year, today.year + 1):
        start = max(date(year, 1, 1), JOINED)
        end = min(date(year, 12, 31), today)
        response = subprocess.check_output([
            "gh", "api", "graphql", "-f", "query=" + QUERY,
            "-f", f"from={start}T00:00:00Z", "-f", f"to={end}T23:59:59Z",
        ])
        collection = json.loads(response)["data"]["user"]["contributionsCollection"]
        for week in collection["contributionCalendar"]["weeks"]:
            for item in week["contributionDays"]:
                day = date.fromisoformat(item["date"])
                if start <= day <= end:
                    counts[day] = item["contributionCount"]
    # Never replace a good card with an incomplete calendar.
    if any(JOINED + DAY * i not in counts for i in range((today - JOINED).days)):
        raise ValueError("Missing contribution dates")
    return counts


def streaks(counts, today):
    current = longest = (0, None)
    previous = None
    for day in sorted(day for day, count in counts.items() if count and day <= today):
        length = current[0] + 1 if previous == day - DAY else 1
        current = length, day
        if length >= longest[0]:
            longest = current
        previous = day
    if previous is None or previous < today - DAY:
        current = (0, None)
    return current, longest


def period(run, today):
    length, end = run
    if not length:
        return "No streak"
    start = end - DAY * (length - 1)
    fmt = "%b %-d" if start.year == today.year else "%b %-d, %Y"
    return end.strftime(fmt) if length == 1 else f"{start:{fmt}} – {end:{fmt}}"


def render(counts, today):
    current, longest = streaks(counts, today)
    total = sum(counts.values())
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="540" height="195" viewBox="0 0 540 195" role="img">
  <title>Ranjeet-220 · {total} contributions · Current streak {current[0]} days · Longest streak {longest[0]} days</title>
  <rect width="540" height="195" rx="8" fill="#1a1b27"/>
  <path d="M180 27v141M360 27v141" stroke="#444863"/>
  <circle cx="270" cy="67" r="39" fill="none" stroke="#70a5fd" stroke-width="4"/>
  <path d="M270 13c2 9 10 11 10 18a10 10 0 0 1-20 0q0-6 5-10l1 6q5-5 4-14" fill="#38bdae" stroke="#1a1b27" stroke-width="3"/>
  <g text-anchor="middle" font-family="DejaVu Sans, sans-serif">
    <g fill="#70a5fd" font-weight="700" font-size="28">
      <text x="90" y="78">{total:,}</text><text x="270" y="78" fill="#38bdae">{current[0]}</text><text x="450" y="78">{longest[0]}</text>
    </g>
    <g fill="#a1bbff" font-weight="700" font-size="15">
      <text x="90" y="133">Total Contributions</text><text x="270" y="133" fill="#38bdae">Current Streak</text><text x="450" y="133">Longest Streak</text>
    </g>
    <g fill="#bf91f3" font-size="12">
      <text x="90" y="158">Sep 21, 2025 – Present</text><text x="270" y="158">{period(current, today)}</text><text x="450" y="158">{period(longest, today)}</text>
    </g>
  </g>
</svg>
"""


if __name__ == "__main__":
    today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    Path("streak.svg").write_text(render(calendar(today), today), encoding="utf-8")
