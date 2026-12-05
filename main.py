import json
import math
import os
from pathlib import Path

def main():
    input_dir = Path("/input")
    if not input_dir.exists() or not input_dir.is_dir():
        input_dir = Path("./input")

    output_dir = Path("/output")
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except Exception:
        output_dir = Path("./output")
        output_dir.mkdir(parents=True, exist_ok=True)

    if not input_dir.exists():
        return

    for in_file in input_dir.glob("*.in"):
        try:
            with open(in_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            continue

        games = data.get("games", [])
        
        # 1. Platform drift gate
        max_n = 0
        for game in games:
            dv = game.get("daily_visits", [])
            if len(dv) > max_n:
                max_n = len(dv)

        if max_n == 0:
            result = {"ranked": []}
        else:
            # build per-day totals across all games
            day_totals = [0] * max_n
            for game in games:
                dv = game.get("daily_visits", [])
                for d, val in enumerate(dv):
                    if d < max_n:
                        day_totals[d] += val

            n = max_n
            mid = n // 2
            first_half = day_totals[:mid]
            second_half = day_totals[mid:]

            first_mean = sum(first_half) / len(first_half) if first_half else 0.0
            second_mean = sum(second_half) / len(second_half) if second_half else 0.0

            if first_mean == 0.0:
                drift = 1.0
            else:
                drift = second_mean / first_mean

            if drift < 1.07:
                result = {"ranked": []}
            else:
                kept = []
                for game in games:
                    visits = game.get("visits", 0)
                    if visits >= 25000:
                        continue

                    dv = game.get("daily_visits", [])
                    # filter days where daily_visits > 0
                    points = []
                    for d, val in enumerate(dv):
                        if val > 0:
                            points.append((d, val))

                    if len(points) < 3:
                        continue

                    # Fit straight line by least squares to (day_index, log(value))
                    xs = [p[0] for p in points]
                    log_ys = [math.log(p[1]) for p in points]

                    mean_x = sum(xs) / len(xs)
                    mean_y = sum(log_ys) / len(log_ys)

                    num = sum((xs[i] - mean_x) * (log_ys[i] - mean_y) for i in range(len(xs)))
                    den = sum((xs[i] - mean_x) ** 2 for i in range(len(xs)))

                    if den == 0:
                        s = 0.0
                    else:
                        s = num / den

                    # R^2 = 1 - SS_res / SS_tot
                    ss_tot = sum((log_ys[i] - mean_y) ** 2 for i in range(len(log_ys)))
                    if ss_tot == 0:
                        r2 = 0.0
                    else:
                        intercept = mean_y - s * mean_x
                        ss_res = sum((log_ys[i] - (s * xs[i] + intercept)) ** 2 for i in range(len(log_ys)))
                        r2 = 1.0 - (ss_res / ss_tot)

                    if s < 0.05 or r2 < 0.8:
                        continue

                    # Level L = median of the last 3 entries of daily_visits
                    if len(dv) >= 3:
                        last3 = sorted(dv[-3:])
                    elif len(dv) > 0:
                        last3 = sorted(dv)
                    else:
                        last3 = [0]

                    m = len(last3)
                    if m % 2 == 1:
                        L = last3[m // 2]
                    else:
                        L = (last3[m // 2 - 1] + last3[m // 2]) / 2.0

                    # Project
                    proj_total = float(visits)
                    level = float(L)
                    rate = min(s, 0.5)

                    for _ in range(30):
                        proj_total += level
                        level *= (1.0 + rate)

                    if proj_total >= 100000.0:
                        gid = game.get("id", "")
                        kept.append((proj_total, gid))

                # Rank kept games by projected total descending, tie-break by id ascending
                # Sort descending by proj_total, ascending by gid
                kept.sort(key=lambda x: (-x[0], x[1]))

                if kept:
                    top_ids = [item[1] for item in kept[:10]]
                else:
                    # check near-miss games: eligible games (visits < 25000) that have at least 3 nonzero daily values
                    near_misses = []
                    for game in games:
                        visits = game.get("visits", 0)
                        if visits >= 25000:
                            continue

                        dv = game.get("daily_visits", [])
                        points = []
                        for d, val in enumerate(dv):
                            if val > 0:
                                points.append((d, val))

                        if len(points) < 3:
                            continue

                        # Fit straight line by least squares to (day_index, log(value))
                        xs = [p[0] for p in points]
                        log_ys = [math.log(p[1]) for p in points]

                        mean_x = sum(xs) / len(xs)
                        mean_y = sum(log_ys) / len(log_ys)

                        num = sum((xs[i] - mean_x) * (log_ys[i] - mean_y) for i in range(len(xs)))
                        den = sum((xs[i] - mean_x) ** 2 for i in range(len(xs)))

                        if den == 0:
                            s = 0.0
                        else:
                            s = num / den

                        # Level L = median of the last 3 entries of daily_visits
                        if len(dv) >= 3:
                            last3 = sorted(dv[-3:])
                        elif len(dv) > 0:
                            last3 = sorted(dv)
                        else:
                            last3 = [0]

                        m = len(last3)
                        if m % 2 == 1:
                            L = last3[m // 2]
                        else:
                            L = (last3[m // 2 - 1] + last3[m // 2]) / 2.0

                        # Project
                        proj_total = float(visits)
                        level = float(L)
                        rate = min(s, 0.5)

                        for _ in range(30):
                            proj_total += level
                            level *= (1.0 + rate)

                        gid = game.get("id", "")
                        near_misses.append((proj_total, gid))

                    if near_misses:
                        near_misses.sort(key=lambda x: (-x[0], x[1]))
                        top_ids = [near_misses[0][1]]
                    else:
                        top_ids = []

                result = {"ranked": top_ids}

        out_file = output_dir / f"{in_file.stem}.out"
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False)

if __name__ == "__main__":
    main()
