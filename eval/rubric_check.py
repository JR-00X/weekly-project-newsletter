#!/usr/bin/env python3
"""
rubric_check.py - automated structural QC for a produced newsletter issue.

Checks the mechanically-verifiable subset of references/evaluation-rubric.md against a single
issue markdown file. The register/structure checks a machine can judge are automated. Two
judgment checks are assisted by heuristics that surface likely defects but still deserve a human
eye: R6 (personal names in the body) and R8 (an item repeated across tiles). Two checks stay
fully MANUAL because they need the source docs: R1 (traceability) and R2 (freshness).

Usage:
    python3 eval/rubric_check.py path/to/YYYY-MM-DD-issue-NN.md
    python3 eval/rubric_check.py            # defaults to the golden example

Exit code: 0 if no FAIL, 1 if any FAIL.
"""
import os
import re
import sys

TILES = [
    "In brief",
    "Progress this week",
    "Coming up",
    "By the numbers",
    "On our radar",
    "Stakeholder actions",
]
OPTIONAL_TILES = ["Team"]

RESET = "\033[0m"; GRN = "\033[32m"; RED = "\033[31m"; YEL = "\033[33m"

# Title-case words that are NOT personal names: months, weekdays, and format/role vocabulary.
ALLOW = set("""
january february march april may june july august september october november december
jan feb mar apr jun jul aug sep sept oct nov dec
monday tuesday wednesday thursday friday saturday sunday
in brief progress coming up by the numbers on our radar team stakeholder actions sign off
demo kickoff mid review beta final charter approval tooling equipment procurement mapping scope
legal finance delivery analytics digital innovation industrial directors enterprise supply chain
data access model pilot rollout closeout sprint sprints cloud search index weekly issue project
internal replies next north south east west sso nda cloud lead pack runbook content inventory
week weeks monday pre setup onboarding backtest horizon adoption quality forecast planner
""".split())


def color(tag):
    return {"PASS": GRN, "FAIL": RED, "MANUAL": YEL}.get(tag, "") + tag + RESET


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def headings(text):
    return [m.group(1).strip() for m in re.finditer(r"^##\s+(.+)$", text, re.M)]


def section(text, name):
    m = re.search(rf"^##\s+{re.escape(name)}.*?$(.*?)(?=^##\s+|\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def bulletcount(block):
    return len(re.findall(r"^\s*-\s+", block, re.M))


def bold_leads(block):
    return [re.sub(r"[.:;,]+$", "", s).strip().lower()
            for s in re.findall(r"^\s*-\s+\*\*(.+?)\*\*", block, re.M)]


def signoff_and_masthead_tokens(text):
    """Project and lead-name tokens that are legitimately title-case; add them to ALLOW so the
    body scan does not flag the project's own name."""
    toks = set()
    mast = re.search(r"```(.+?)```", text, re.S)
    tail = text.rsplit("---", 1)[-1] if "---" in text else ""
    for chunk in [mast.group(1) if mast else "", tail]:
        for w in re.findall(r"[A-Za-z][A-Za-z'-]+", chunk):
            toks.add(w.lower())
    return toks


def scan_body(text):
    """The reported body only: strip the masthead code block, HTML comments, image lines,
    heading lines, and the sign-off (everything after the last '---')."""
    body = text.rsplit("---", 1)[0] if "---" in text else text
    body = re.sub(r"```.*?```", " ", body, flags=re.S)      # masthead
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.S)     # comments
    body = re.sub(r"^!\[.*$", " ", body, flags=re.M)         # image embeds
    body = re.sub(r"^#{1,6}\s.*$", " ", body, flags=re.M)    # headings
    return body


def find_names(text):
    """Return likely personal names in the reported body. Two patterns:
    an initial-surname (A. Morel), and a First Last bigram where neither word is allow-listed."""
    allow = ALLOW | signoff_and_masthead_tokens(text)
    body = scan_body(text)
    hits = []
    for m in re.finditer(r"\b[A-Z]\.\s?[A-Z][a-z]{2,}\b", body):
        hits.append(m.group(0))
    for m in re.finditer(r"\b([A-Z][a-z]{2,})\s+([A-Z][a-z]{2,})\b", body):
        a, b = m.group(1), m.group(2)
        if a.lower() not in allow and b.lower() not in allow:
            hits.append(m.group(0))
    # de-dupe, keep order
    seen = set(); out = []
    for h in hits:
        if h not in seen:
            seen.add(h); out.append(h)
    return out


def find_cross_tile_repeats(text):
    """A bold lead-word appearing as a bullet in two or more different tiles."""
    tile_names = TILES + [h for h in headings(text) if h.split(" (")[0] in OPTIONAL_TILES]
    lead_to_tiles = {}
    for t in tile_names:
        for lead in bold_leads(section(text, t)):
            lead_to_tiles.setdefault(lead, set()).add(t)
    return {lead: sorted(ts) for lead, ts in lead_to_tiles.items() if len(ts) >= 2}


def check(text):
    results = []

    def add(cid, ok, msg, manual=False):
        tag = "MANUAL" if manual else ("PASS" if ok else "FAIL")
        results.append((cid, tag, msg))

    hs = headings(text)

    present = [t for t in TILES if t in hs]
    order_ok = present == [h for h in hs if h in TILES]
    add("S1", present == TILES and order_ok, f"tiles present/ordered: found {present}")

    mast = re.search(r"```(.+?)```", text, re.S)
    mast_ok = bool(mast) and "Weekly" in mast.group(1) and "Issue" in mast.group(1) \
        and "ISO week" in mast.group(1)
    add("S2", mast_ok, "masthead block has wordmark/issue/ISO week")

    img = re.search(r"^!\[.*\]\(.*\.png\)$", text, re.M)
    pct_in_img = bool(img) and "%" in img.group(0)
    add("R7", bool(img) and not pct_in_img, "roadmap image embedded, no % on the image reference")

    add("R5a", ("—" not in text and "–" not in text), "no em-dash or en-dash")

    emoji = re.search(r"[\U0001F000-\U0001FAFF☀-➿]", text)
    add("R5b", emoji is None, "no emoji")

    table_rows = [ln for ln in text.splitlines() if re.match(r"^\s*\|.*\|\s*$", ln)]
    add("R5c", len(table_rows) == 0, f"no finance/table rows in body (found {len(table_rows)})")

    words = len(re.findall(r"\w+", text))
    add("R3", words < 500, f"length under 500 words (found {words})")

    radar_bullets = bulletcount(section(text, "On our radar"))
    add("R4", radar_bullets >= 1, f"On our radar has >=1 item (found {radar_bullets})")

    prog_bold = len(re.findall(r"^\s*-\s+\*\*", section(text, "Progress this week"), re.M))
    add("S4", 3 <= prog_bold <= 5, f"Progress has 3-5 bold-lead items (found {prog_bold})")

    nums = section(text, "By the numbers")
    budget_ok = bool(re.search(r"out of", nums)) and bool(re.search(r"[€$£]|envelope", nums))
    add("S5", budget_ok, "By the numbers has a one-line budget (committed+spent vs envelope)")

    tail = text.rsplit("---", 1)[-1]
    signoff_ok = bool(re.search(r"\*.+\*", tail)) and "Next issue" in tail
    add("S6", signoff_ok, "sign-off present with next-issue date")

    # R6 (assisted): likely personal names in the reported body
    names = find_names(text)
    add("R6", not names,
        "no personal names in the reported body (sign-off excepted)"
        + ("" if not names else f" -- REVIEW likely names: {names}"))

    # R8 (assisted): an item repeated across tiles
    repeats = find_cross_tile_repeats(text)
    add("R8", not repeats,
        "no bold-lead item repeated across tiles"
        + ("" if not repeats else f" -- REVIEW repeats: {repeats}"))

    # Fully manual: need the source docs
    add("R1", True, "traceability to source docs (needs the source docs)", manual=True)
    add("R2", True, "Progress items changed state this week (needs the source docs)", manual=True)

    return results


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default = os.path.join(here, "..", "examples", "northwind-2026-05-15-issue-01.md")
    path = sys.argv[1] if len(sys.argv) > 1 else default
    if not os.path.exists(path):
        sys.exit(f"issue file not found: {path}")

    text = load(path)
    results = check(text)

    print(f"rubric_check: {os.path.relpath(path)}\n")
    fails = manual = 0
    for cid, tag, msg in results:
        if tag == "FAIL":
            fails += 1
        if tag == "MANUAL":
            manual += 1
        print(f"  [{color(tag)}] {cid:4s} {msg}")
    auto = len(results) - manual
    passed = auto - fails
    print(f"\n  automated: {passed}/{auto} passed, {fails} failed; {manual} manual checks flagged")
    print("  verdict:", (GRN + "PASS" + RESET) if fails == 0 else (RED + "FAIL" + RESET))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
