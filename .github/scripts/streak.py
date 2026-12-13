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
    if any(JOINED + DAY * i not in counts for i in range((today - JOINED).days + 1)):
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
    start = today - 364 * DAY
    recent = [value for day, value in counts.items() if start <= day <= today]
    active = sum(value > 0 for value in recent)
    metrics = [
        ("Contributions", sum(recent), "Last 365 days", "#70a5fd"),
        ("Active days", active, "Last 365 days", "#56d364"),
        ("Current streak", current[0], period(current, today), "#38bdae"),
        ("Longest streak", longest[0], period(longest, today), "#bf91f3"),
    ]
    title = " · ".join(f"{label}: {value}" for label, value, _, _ in metrics)
    items = []
    for index, (label, value, detail, color) in enumerate(metrics):
        x = 95 + index * 190
        items.append(f"""
    <text x="{x}" y="75" fill="{color}" font-size="34" font-weight="700">{value:,}</text>
    <text x="{x}" y="107" fill="#dce3ff" font-size="16" font-weight="600">{label}</text>
    <text x="{x}" y="131" fill="#a1b1d8" font-size="11">{detail}</text>""")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="760" height="165" viewBox="0 0 760 165" role="img">
  <title>Ranjeet-220 · {title}</title>
  <rect width="760" height="165" rx="12" fill="#1a1b27"/>
  <path d="M190 32v101M380 32v101M570 32v101" stroke="#3a415b"/>
  <g text-anchor="middle" font-family="DejaVu Sans, sans-serif">{"".join(items)}
  </g>
</svg>
"""


if __name__ == "__main__":
    today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    Path("streak.svg").write_text(render(calendar(today), today), encoding="utf-8")
