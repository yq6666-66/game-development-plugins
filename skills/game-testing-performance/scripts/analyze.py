"""Validate local game telemetry and compare like-for-like runs. Python 3.9+."""
import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean

SCALE = {"s": 1000, "ms": 1, "us": .001, "ns": .000001}
METRICS = {"frame_interval", "cpu_frame", "gpu_frame", "cpu_submit", "gpu_section",
           "process", "physics", "game_thread", "render_thread"}
KEYS = ("platform", "version", "device", "build", "scene", "route", "quality", "warmup")
LIMIT = 32 * 1024 * 1024


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate JSON key")
    return data


def reject_constant(value):
    raise ValueError("non-finite number: " + value)


def load(path):
    with path.open("rb") as source:
        data = source.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("exceeds 32 MiB")
    return json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique,
                      parse_constant=reject_constant)


def summarize(run, budget=None):
    if not isinstance(run, dict) or type(run.get("schema")) is not int or run["schema"] != 1:
        raise ValueError("expected schema 1")
    for k in KEYS[:-1] + ("variant",):
        if not isinstance(run.get(k), str) or not run[k].strip() or len(run[k]) > 256:
            raise ValueError("missing or invalid " + k)
    if type(run.get("warmup")) is not int or run["warmup"] < 0 or type(run.get("complete")) is not bool:
        raise ValueError("invalid warmup or complete")
    rows = run.get("samples")
    if not isinstance(rows, list) or not 1 <= len(rows) <= 200000:
        raise ValueError("expected 1..200000 samples")
    times, skipped, seen = defaultdict(list), defaultdict(Counter), set()
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"invalid row {i}")
        frame, metric, unit, status = (row.get(k) for k in ("frame", "metric", "unit", "status"))
        if (type(frame) is not int or frame < 0 or not isinstance(metric, str)
                or metric not in METRICS or not isinstance(unit, str) or unit not in SCALE):
            raise ValueError(f"invalid frame, metric or unit at {i}")
        if (frame, metric) in seen:
            raise ValueError(f"duplicate frame and metric at {i}")
        seen.add((frame, metric))
        if status in ("unavailable", "invalid", "pending", "lost"):
            skipped[metric][status] += 1
            continue
        if status != "ok":
            raise ValueError(f"unknown status at {i}")
        value = row.get("value")
        if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 1e15:
            raise ValueError(f"invalid time at {i}")
        if value == 0 and metric == "frame_interval":
            skipped[metric]["zero_interval"] += 1
            continue
        times[metric].append(value * SCALE[unit])

    result = {k: run[k] for k in KEYS + ("variant", "complete")}
    result["metrics"] = {}
    for name in sorted(times.keys() | skipped.keys()):
        values = sorted(times[name])
        n = len(values)
        stats = {"valid": n, "excluded": dict(skipped[name]), "mean_ms": fmean(values) if n else None,
                 "max_ms": max(values, default=None)}
        for p in (95, 99):
            stats[f"p{p}_ms"] = values[math.ceil(n*p/100)-1] if n >= 100//(100-p) else None
        if name == "frame_interval" and budget is not None:
            stats["budget_ms"] = budget
            stats["over_budget"] = sum(t > budget for t in values) if n else None
        result["metrics"][name] = stats
    return result


def compare(a, b):
    blockers = [k for k in KEYS if a[k] != b[k] or
                str(a[k]).strip().lower() in ("unknown", "unspecified", "n/a", "default", "未知")]
    if not (a["complete"] and b["complete"]):
        blockers.append("incomplete")
    if a["variant"] == b["variant"]:
        blockers.append("same variant")
    deltas, omitted = {}, {}
    for name in sorted(a["metrics"].keys() | b["metrics"].keys()):
        left, right = (r["metrics"].get(name, {}) for r in (a, b))
        if not left or not right:
            omitted[name] = "missing metric"
        elif min(left["valid"], right["valid"]) < 20:
            omitted[name] = "fewer than 20 valid samples"
        elif not blockers:
            deltas[name] = {k: right[k] - left[k] for k in ("mean_ms", "p95_ms")}
    return {"blockers": blockers, "omitted": omitted, "delta_b_minus_a_ms": deltas}


def fmt(n):
    return "n/a" if n is None else f"{n:.4f}"


def label(value):
    # Keep labels from recordings inert when displaying the Markdown report.
    return "".join(c if c.isalnum() or c in " .,:-/" else " " for c in str(value))


def markdown(report):
    lines = ["# Frame timing / 帧耗时", ""]
    for i, run in enumerate(report["runs"]):
        lines += ["## " + "AB"[i] + (" (incomplete / 未完成)" if not run["complete"] else ""),
                  "", " · ".join(f"{k}={label(run[k])}" for k in KEYS + ("variant",)),
                  "", "| Metric (ms) | Valid | Mean | P95 | P99 | Max | Excluded |",
                  "|---|---:|---:|---:|---:|---:|---|"]
        for key, stat in run["metrics"].items():
            values = " | ".join(fmt(stat[s]) for s in ("mean_ms", "p95_ms", "p99_ms", "max_ms"))
            why = ", ".join(f"{k}={v}" for k, v in stat["excluded"].items()) or "0"
            lines.append(f"| {key} | {stat['valid']} | {values} | {why} |")
        lines.append("")
        frame = run["metrics"].get("frame_interval", {})
        if "budget_ms" in frame:
            total = frame["over_budget"]
            lines.append(f"Frames > {frame['budget_ms']} ms / 超预算帧数 = {total if total is not None else 'n/a'}")
    if "comparison" in report:
        c = report["comparison"]
        lines += ["", "## B − A (ms)"]
        if c["blockers"]:
            lines.append("Not comparable / 无法比较 — " + ", ".join(c["blockers"]))
        for name, reason in c["omitted"].items():
            lines.append(f"\n{name} — {reason}")
        for name, d in c["delta_b_minus_a_ms"].items():
            lines.append(f"\n{name} — mean {fmt(d['mean_ms'])}, P95 {fmt(d['p95_ms'])}")
    return "\n".join(lines) + "\n\nn/a = missing or insufficient data / 缺测或样本不足。"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--budget-ms", type=float)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.budget_ms is not None and not 0 < args.budget_ms < math.inf:
        parser.error("budget must be positive and finite")
    try:
        report = {"runs": [summarize(load(p), args.budget_ms) for p in (args.run, args.compare) if p]}
        if args.compare:
            report["comparison"] = compare(*report["runs"])
        print(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2) if args.json else markdown(report))
    except (OSError, ValueError, RecursionError, TypeError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
