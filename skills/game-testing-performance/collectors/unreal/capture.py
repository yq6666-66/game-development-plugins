"""Launch an authorized UE development build or import a saved, uncompressed CSV."""
import argparse
import csv
import json
import math
from pathlib import Path
import subprocess
import time

COLUMNS = {"FrameTime": "frame_interval", "GameThreadTime": "game_thread",
           "RenderThreadTime": "render_thread", "GPUFrameTime": "gpu_frame"}


def convert(path, info, columns, unit="ms", expected=None):
    if path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError("CSV exceeds 64 MiB")
    samples = []
    frames = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        header = [x.strip() for x in next(rows, [])]
        if len(set(columns.values())) != len(columns):
            raise ValueError("Map each metric once")
        if any(header.count(name) > 1 for name in columns):
            raise ValueError("Ambiguous CSV header")
        indexes = {header.index(name): m for name, m in columns.items() if name in header}
        if not indexes or "frame_interval" not in indexes.values():
            raise ValueError("Missing frame time. Confirm header and --column mapping")
        for row in rows:
            if not row:
                continue
            if row[0].strip().lower() == "[metadata]":
                break
            if [s.strip() for s in row] == header:
                continue
            if len(row) != len(header) or frames >= 10000:
                raise ValueError("Truncated row or more than 10000 frames")
            frames += 1
            for col, metric in indexes.items():
                raw = row[col].strip()
                item = dict(frame=frames, metric=metric, unit=unit, status="unavailable")
                if raw:
                    try:
                        value = float(raw)
                    except ValueError:
                        value = math.nan
                    if not math.isfinite(value) or value < 0:
                        item["status"] = "invalid"
                    elif value > 0:
                        item.update(value=value, status="ok")
                samples.append(item)
    if not frames:
        raise ValueError("No data rows")
    return dict(info, platform="unreal", schema=1, warmup=0, samples=samples,
                complete=frames == expected, observed_frames=frames,
                missing_columns=[k for k in columns if k not in header])


def capture(exe, directory, frames, timeout):
    exe = exe.resolve(strict=True)
    if not exe.is_file() or (exe.suffix.lower() != ".exe" and exe.suffix):
        raise ValueError("Specify an executable development build")
    if not directory.is_dir():
        raise ValueError("Supply an existing dedicated capture folder")
    before = set(directory.glob("*.csv"))
    process = subprocess.Popen([str(exe), "-csvCaptureFrames=" + str(frames)],
                               cwd=exe.parent)
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            if process.returncode:
                raise ValueError("Build exited with error")
            files = set(directory.glob("*.csv")) - before
            if len(files) > 1:
                raise ValueError("Multiple new files. Select one manually with --csv")
            if not files:
                raise ValueError("No new CSV. Check profiler, compression and directory")
            path = files.pop()
            if path.is_symlink() or not path.is_file():
                raise ValueError("Expected a regular file")
            return path
        time.sleep(0.25)
    raise ValueError("Timeout waiting for game exit. Close it manually and import with --csv")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--csv", type=Path)
    source.add_argument("--exe", type=Path)
    p.add_argument("--directory", type=Path)
    p.add_argument("--timeout", type=int, default=180)
    p.add_argument("--frames", type=int, required=True, help="expected rows including startup")
    p.add_argument("--unit", choices=("ms", "s", "ns", "us"), default="ms")
    p.add_argument("--column", action="append", default=[], help="metric=exact header")
    p.add_argument("--out", required=True, type=Path)
    labels = ("device", "version", "scene", "route", "quality", "build", "variant")
    for field in labels:
        p.add_argument("--" + field, required=True)
    a = p.parse_args()
    if not 1 <= a.frames <= 10000 or not 1 <= a.timeout <= 3600:
        p.error("Use 1..10000 frames and 1..3600 seconds")
    if a.out.exists() or not a.out.parent.is_dir():
        p.error("Use a new output filename in an existing directory")
    if a.exe and not a.directory:
        p.error("Pass --directory for launch")
    columns = COLUMNS.copy()
    for specification in a.column:
        metric, _, header = specification.partition("=")
        if not header or metric not in COLUMNS.values():
            p.error("Use metric=header with a supported metric")
        columns = {k: v for k, v in columns.items() if v != metric}
        if header in columns:
            p.error("Header mapped twice")
        columns[header] = metric
    try:
        path = a.csv or capture(a.exe, a.directory, a.frames, a.timeout)
        data = convert(path, {k: getattr(a, k) for k in labels}, columns, a.unit, a.frames)
        with a.out.open("x", encoding="utf-8") as output:
            json.dump(data, output, allow_nan=False)
        if not data["complete"]:
            p.error("Incomplete capture saved. Check expected frame count")
    except (KeyboardInterrupt, OSError, ValueError, csv.Error) as exc:
        p.error(f"{exc!s}. If launched, close the test build manually")


if __name__ == "__main__":
    main()
