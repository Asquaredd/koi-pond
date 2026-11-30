"""Feed the koi. Each run = one meal: the koi grows and the pond README is redrawn."""
import json, random, datetime as dt, pathlib

STATE = pathlib.Path("state.json")
now = dt.datetime.now(dt.timezone.utc)
s = json.loads(STATE.read_text()) if STATE.exists() else {"born": now.isoformat(), "meals": 0, "days": {}}

s["meals"] += 1
day = now.date().isoformat()
s["days"][day] = s["days"].get(day, 0) + 1
s["last"] = now.isoformat()

# streak = consecutive days (ending today) with all 3 meals
streak, d = 0, now.date()
while s["days"].get(d.isoformat(), 0) >= 3:
    streak, d = streak + 1, d - dt.timedelta(days=1)
s["streak"] = streak

length = 1 + s["meals"] // 9  # grows one segment every 3 full days of meals
koi = "><" + "(" * min(length, 12) + "°>"
rnd = random.Random(s["meals"])
W = 44
water = [[rnd.choice("  ~ ~   ~ ") for _ in range(W)] for _ in range(6)]
row, col = rnd.randrange(1, 5), rnd.randrange(0, W - len(koi))
water[row][col:col + len(koi)] = koi
water[row - 1][col + len(koi) - 1] = "o"  # bubble
pellets = "• " * s["days"][day]
pond = "\n".join("│" + "".join(r) + "│" for r in water)
STATE.write_text(json.dumps(s, indent=1))

pathlib.Path("README.md").write_text(f"""# 🐟 koi pond

A koi that has to be fed **3 times a day**. Every meal is a commit.

```
╭{'─' * W}╮
{pond}
╰{'─' * W}╯
```

| | |
|---|---|
| meals eaten | {s['meals']} |
| today | {pellets}({s['days'][day]}/3) |
| full-belly streak | {streak} day{'s' * (streak != 1)} |
| length | {length} |
| last fed | {now:%Y-%m-%d %H:%M} UTC |

Fed automatically by [`.github/workflows/feed.yml`](.github/workflows/feed.yml) at 08:00, 14:00 and 20:00 UTC, or by hand: `python feed.py && git commit -am feed && git push`.
""", encoding="utf-8")
print(f"fed: meal {s['meals']}, today {s['days'][day]}/3, streak {streak}")
