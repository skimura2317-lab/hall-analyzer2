from collections import defaultdict

def _n(v):
    try:
        return int(v)
    except Exception:
        return 0

def _pct(a, b):
    return round((a / b) * 100, 1) if b else 0.0

def calc_daily(rows: list[dict]) -> dict:
    total = len(rows)
    win_count = sum(1 for r in rows if _n(r["diff"]) > 0)
    total_diff = sum(_n(r["diff"]) for r in rows)
    avg_diff = round(total_diff / total) if total else 0
    win_rate = _pct(win_count, total)

    machine_map = defaultdict(list)
    for r in rows:
        machine_map[r["machine_name"]].append(r)

    machine_rank = []
    for machine, items in machine_map.items():
        count = len(items)
        wins = sum(1 for x in items if _n(x["diff"]) > 0)
        avg = round(sum(_n(x["diff"]) for x in items) / count) if count else 0
        max_diff = max((_n(x["diff"]) for x in items), default=0)
        over_1000 = sum(1 for x in items if _n(x["diff"]) >= 1000)
        rate = _pct(wins, count)
        score = round(rate + avg / 80 + over_1000 * 8 + (8 if count >= 3 else 0), 1)
        machine_rank.append({
            "machine": machine,
            "count": count,
            "wins": wins,
            "rate": rate,
            "avg": avg,
            "max_diff": max_diff,
            "over_1000_ratio": _pct(over_1000, count),
            "score": score,
        })
    machine_rank.sort(key=lambda x: x["score"], reverse=True)

    sorted_rows = sorted(rows, key=lambda x: (_n(x["unit_no"]), x["unit_no"]))

    tails = []
    for d in range(10):
        items = [r for r in rows if str(r["unit_no"]).endswith(str(d))]
        if not items:
            continue
        wins = sum(1 for x in items if _n(x["diff"]) > 0)
        avg = round(sum(_n(x["diff"]) for x in items) / len(items))
        tails.append({"tail": d, "count": len(items), "rate": _pct(wins, len(items)), "avg": avg})
    tails.sort(key=lambda x: (x["rate"], x["avg"]), reverse=True)

    corners = [r for i, r in enumerate(sorted_rows) if i in {0, 1, len(sorted_rows)-2, len(sorted_rows)-1}]
    centers = [r for i, r in enumerate(sorted_rows) if 1 < i < len(sorted_rows)-2]
    corner_avg = round(sum(_n(x["diff"]) for x in corners) / len(corners)) if corners else 0
    center_avg = round(sum(_n(x["diff"]) for x in centers) / len(centers)) if centers else 0

    nami = detect_nami(sorted_rows)

    return {
        "total": total,
        "win_count": win_count,
        "total_diff": total_diff,
        "avg_diff": avg_diff,
        "win_rate": win_rate,
        "machine_rank": machine_rank,
        "tails": tails,
        "corner_avg": corner_avg,
        "center_avg": center_avg,
        "nami": nami,
        "rows": sorted_rows,
    }

def detect_nami(sorted_rows: list[dict]) -> list[dict]:
    nami = []
    for i in range(len(sorted_rows) - 2):
        a, b, c = sorted_rows[i:i+3]
        ua, ub, uc = _n(a["unit_no"]), _n(b["unit_no"]), _n(c["unit_no"])
        if ub != ua + 1 or uc != ub + 1:
            continue
        trio = [a, b, c]
        wins = sum(1 for x in trio if _n(x["diff"]) > 0)
        avg = round(sum(_n(x["diff"]) for x in trio) / 3)
        same_machine = len({x["machine_name"] for x in trio}) == 1
        confidence = max(0, min(100, 30 + wins * 15 + (15 if avg > 1200 else 8 if avg > 0 else 0) + (10 if same_machine else 0)))
        if wins >= 2 or avg > 300:
            nami.append({
                "start": ua,
                "end": uc,
                "machines": " / ".join(sorted({x["machine_name"] for x in trio})),
                "wins": wins,
                "avg": avg,
                "same_machine": same_machine,
                "confidence": confidence,
            })
    nami.sort(key=lambda x: x["confidence"], reverse=True)
    return nami

def calc_trend(rows: list[dict]) -> dict:
    day_map = defaultdict(list)
    machine_map = defaultdict(list)

    for r in rows:
        day_map[(r["play_date"], r["hall_name"], r.get("normalized_event_name", ""))].append(r)
        machine_map[r["machine_name"]].append(r)

    days = []
    for (play_date, hall_name, normalized_event_name), items in day_map.items():
        count = len(items)
        wins = sum(1 for x in items if _n(x["diff"]) > 0)
        total_diff = sum(_n(x["diff"]) for x in items)
        days.append({
            "play_date": play_date,
            "hall_name": hall_name,
            "normalized_event_name": normalized_event_name,
            "count": count,
            "win_rate": _pct(wins, count),
            "avg_diff": round(total_diff / count) if count else 0,
            "total_diff": total_diff,
        })
    days.sort(key=lambda x: (x["play_date"], x["hall_name"]), reverse=True)

    machine_stats = []
    for machine, items in machine_map.items():
        count = len(items)
        wins = sum(1 for x in items if _n(x["diff"]) > 0)
        avg = round(sum(_n(x["diff"]) for x in items) / count) if count else 0
        hit_dates = len({x["play_date"] for x in items if _n(x["diff"]) >= 1000})
        show_dates = len({x["play_date"] for x in items})
        rate = _pct(wins, count)
        score = round(rate + avg / 80 + hit_dates * 5 + show_dates, 1)
        machine_stats.append({
            "machine": machine,
            "count": count,
            "show_dates": show_dates,
            "rate": rate,
            "avg": avg,
            "hit_dates": hit_dates,
            "score": score,
        })
    machine_stats.sort(key=lambda x: x["score"], reverse=True)

    tail_stats = []
    for d in range(10):
        items = [r for r in rows if str(r["unit_no"]).endswith(str(d))]
        if not items:
            continue
        wins = sum(1 for x in items if _n(x["diff"]) > 0)
        tail_stats.append({
            "tail": d,
            "count": len(items),
            "rate": _pct(wins, len(items)),
            "avg": round(sum(_n(x["diff"]) for x in items) / len(items)),
        })
    tail_stats.sort(key=lambda x: (x["rate"], x["avg"]), reverse=True)

    recurrence = calc_recurrence(rows)

    return {
        "days": days,
        "machine_stats": machine_stats,
        "tail_stats": tail_stats,
        "recurrence": recurrence,
    }

def calc_recurrence(rows: list[dict]) -> dict:
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["play_date"]].append(r)

    interval_counter = defaultdict(int)
    machine_counter = defaultdict(int)

    for date, items in by_day.items():
        sorted_rows = sorted(items, key=lambda x: (_n(x["unit_no"]), x["unit_no"]))
        for n in detect_nami(sorted_rows):
            key = f'{n["start"]}-{n["end"]}'
            interval_counter[key] += 1
        positive_machines = {x["machine_name"] for x in items if _n(x["diff"]) > 0}
        for m in positive_machines:
            machine_counter[m] += 1

    top_intervals = sorted(
        [{"interval": k, "count": v} for k, v in interval_counter.items()],
        key=lambda x: x["count"],
        reverse=True
    )[:10]
    top_machines = sorted(
        [{"machine": k, "count": v} for k, v in machine_counter.items()],
        key=lambda x: x["count"],
        reverse=True
    )[:10]

    return {"top_intervals": top_intervals, "top_machines": top_machines}

def calc_prediction(rows: list[dict]) -> dict:
    if not rows:
        return {"machine_predictions": [], "tail_predictions": [], "nami_predictions": []}

    day_map = defaultdict(list)
    for r in rows:
        day_map[r["play_date"]].append(r)

    machine_points = defaultdict(float)
    tail_points = defaultdict(float)
    nami_points = defaultdict(float)

    for date, items in day_map.items():
        daily = calc_daily(items)
        for idx, m in enumerate(daily["machine_rank"][:5]):
            machine_points[m["machine"]] += max(1, 6 - idx) + (m["rate"] / 50) + (m["avg"] / 1000)
        for idx, t in enumerate(daily["tails"][:3]):
            tail_points[str(t["tail"])] += max(1, 4 - idx) + (t["rate"] / 60) + (t["avg"] / 1200)
        for idx, n in enumerate(daily["nami"][:5]):
            key = f'{n["start"]}-{n["end"]}'
            nami_points[key] += max(1, 6 - idx) + (n["confidence"] / 30) + (n["avg"] / 1500)

    machine_predictions = sorted(
        [{"machine": k, "score": round(v, 1)} for k, v in machine_points.items()],
        key=lambda x: x["score"],
        reverse=True
    )[:10]
    tail_predictions = sorted(
        [{"tail": k, "score": round(v, 1)} for k, v in tail_points.items()],
        key=lambda x: x["score"],
        reverse=True
    )[:10]
    nami_predictions = sorted(
        [{"interval": k, "score": round(v, 1)} for k, v in nami_points.items()],
        key=lambda x: x["score"],
        reverse=True
    )[:10]

    return {
        "machine_predictions": machine_predictions,
        "tail_predictions": tail_predictions,
        "nami_predictions": nami_predictions,
        "source_days": len(day_map),
    }
