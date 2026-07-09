#!/usr/bin/env python3
"""
roadmap_chart.py - a small roadmap / gantt strip for a weekly project newsletter.

Draws the macro milestones and demo dates on a single timeline bar and fills the
bar to a reference date. The fill and the "today" marker show progress; no numeric
percentage is printed on the chart (a deliberate design choice: the visual carries
the progress, a number invites debate about the denominator).

Milestones are NOT hardcoded. They are read from a JSON config so the same script
serves any project. Point --config at your own file (see assets/roadmap.config.example.json).

Output: <out-dir>/<ref-date>-roadmap.png   (default out-dir: ./charts next to the config)

Usage:
    python3 roadmap_chart.py 2026-05-15
    python3 roadmap_chart.py 2026-05-15 --config path/to/roadmap.config.json
    python3 roadmap_chart.py 2026-05-15 --config roadmap.config.json --out charts/

Config schema (JSON):
    {
      "title": "Project Northwind roadmap",
      "project_start": "2026-03-02",
      "project_end":   "2026-09-18",
      "milestones": [
        {"label": "Approval", "date": "2026-03-02", "status": "done"},
        {"label": "Demo 1",   "date": "2026-06-26", "status": "upcoming"}
      ]
    }
    status is one of: done | wip | upcoming
"""
import argparse
import json
import os
import sys
from datetime import date, datetime


def _parse_date(s):
    return datetime.strptime(s, "%Y-%m-%d").date()


def load_config(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except json.JSONDecodeError as e:
        sys.exit(f"config error: {path} is not valid JSON ({e}). "
                 f"Check for a trailing comma or an unquoted key.")
    except OSError as e:
        sys.exit(f"config error: cannot read {path} ({e}).")
    for key in ("project_start", "project_end", "milestones"):
        if key not in cfg:
            sys.exit(f"config error: missing required key '{key}' in {path}")
    cfg["project_start"] = _parse_date(cfg["project_start"])
    cfg["project_end"] = _parse_date(cfg["project_end"])
    ms = []
    for m in cfg["milestones"]:
        status = m.get("status", "upcoming")
        if status not in ("done", "wip", "upcoming"):
            sys.exit(f"config error: bad status '{status}' for milestone '{m.get('label')}'")
        ms.append((m["label"], _parse_date(m["date"]), status))
    cfg["milestones"] = ms
    cfg.setdefault("title", "Project roadmap")
    return cfg


# --- brand tokens (paper/teal/amber/ink; swap for your own palette if needed) --
PAPER = "#fbfaf5"
TEAL = "#0d9488"
AMBER = "#b45309"
INK = "#1a1a1a"
GREY = "#b8b3a8"
HAIR = "#d9d4c8"
TRACK = "#efece3"


def main():
    ap = argparse.ArgumentParser(description="Draw a roadmap strip for the weekly newsletter.")
    ap.add_argument("ref_date", nargs="?", help="reference date YYYY-MM-DD (default: today)")
    ap.add_argument("--config", default=None,
                    help="path to roadmap.config.json (default: ./roadmap.config.json)")
    ap.add_argument("--out", default=None,
                    help="output directory for the PNG (default: ./charts next to the config)")
    args = ap.parse_args()

    ref = _parse_date(args.ref_date) if args.ref_date else date.today()

    config_path = args.config or os.path.join(os.getcwd(), "roadmap.config.json")
    if not os.path.exists(config_path):
        sys.exit(f"config not found: {config_path}\n"
                 f"Pass --config, or copy assets/roadmap.config.example.json to roadmap.config.json.")
    cfg = load_config(config_path)

    project_start = cfg["project_start"]
    project_end = cfg["project_end"]
    milestones = cfg["milestones"]

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        sys.exit("matplotlib is required to draw the roadmap. Install it with: "
                 "pip install matplotlib")

    span = (project_end - project_start).days
    if span <= 0:
        sys.exit("config error: project_end must be after project_start")
    elapsed = max(0, min(span, (ref - project_start).days))
    pct = round(100 * elapsed / span)

    def fx(d):  # date -> x fraction 0..1
        return (d - project_start).days / span

    fig, ax = plt.subplots(figsize=(9, 1.9), dpi=200)
    fig.patch.set_facecolor(PAPER)
    ax.set_facecolor(PAPER)

    h = 0.16
    ax.add_patch(plt.Rectangle((0, -h / 2), 1, h, color=TRACK, ec=HAIR, lw=0.8, zorder=1))
    ax.add_patch(plt.Rectangle((0, -h / 2), fx(ref), h, color=TEAL, alpha=0.22, zorder=2))

    face = {"done": TEAL, "wip": AMBER, "upcoming": "#ffffff"}
    edge = {"done": TEAL, "wip": AMBER, "upcoming": GREY}
    for i, (label, d, status) in enumerate(milestones):
        xi = fx(d)
        up = (i % 2 == 0)
        ly = 0.34 if up else -0.34
        va = "bottom" if up else "top"
        ax.plot([xi, xi], [0.10 if up else -0.10, ly * 0.9], color=HAIR, lw=0.7, zorder=3)
        ax.scatter([xi], [0], s=70, marker="D", color=face[status],
                   edgecolors=edge[status], linewidths=1.3, zorder=4)
        # day-of-month without a leading zero, computed portably (avoids the
        # platform-specific strftime %-d / %#d directive so it runs on Windows too)
        ax.text(xi, ly, f"{label}\n{d.day} {d.strftime('%b')}", ha="center", va=va,
                fontsize=7.2, color=INK, linespacing=1.2)

    ax.plot([fx(ref), fx(ref)], [-0.22, 0.22], color=INK, lw=1.1,
            ls=(0, (3, 2)), zorder=5)
    ax.text(fx(ref), 0.60, "today", ha="center", va="bottom", fontsize=6.5,
            color=INK, fontweight="bold")

    ax.text(0.0, 0.82, cfg["title"], ha="left", va="center",
            fontsize=10, color=INK, fontweight="bold")

    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.78, 1.0)
    ax.axis("off")

    out_dir = args.out or os.path.join(os.path.dirname(os.path.abspath(config_path)), "charts")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{ref.isoformat()}-roadmap.png")
    # metadata={"Software": None} strips the matplotlib version string from the PNG, so the
    # image does not carry an environment fingerprint and is stable across matplotlib versions
    fig.savefig(out, facecolor=PAPER, bbox_inches="tight", pad_inches=0.15,
                metadata={"Software": None})
    print(f"wrote {out}  ({pct}% elapsed, {elapsed}/{span} days)")


if __name__ == "__main__":
    main()
