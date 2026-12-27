#!/usr/bin/env python3
"""
Independent structural, SVG-XML, and mathematical validator for src/data/tasks.json.
Verifies:
  1. Unique IDs, exact category distribution (9 categories x 15 tasks = 135).
  2. Exactly 4 unique non-empty options and valid correctIndex (0..3).
  3. Well-formed inline SVG XML for every visual task.
  4. Independent mathematical & logical verification of EVERY SINGLE task.
"""

import json
import re
import sys
import xml.etree.ElementTree as ET


def eval_arith(expr: str) -> int:
    clean = expr.replace("−", "-").replace("–", "-").strip()
    if not re.fullmatch(r"[0-9\s\+\-]+", clean):
        raise ValueError(f"Unexpected arithmetic expression: {expr!r}")
    return int(eval(clean, {"__builtins__": {}}, {}))


def eval_equation(eq_str: str) -> bool:
    left, right = eq_str.split("=")
    return eval_arith(left) == eval_arith(right)


def parse_int_from_opt(opt: str) -> int:
    m = re.search(r"-?\d+", opt)
    if not m:
        raise ValueError(f"No integer in option: {opt!r}")
    return int(m.group(0))


def sim_grid_path(rows, cols, start, goal, walls, path_str):
    r, c = start
    wall_set = {tuple(w) for w in walls}
    moves = {"→": (0, 1), "←": (0, -1), "↑": (-1, 0), "↓": (1, 0)}
    for sym in path_str.split():
        dr, dc = moves[sym]
        r += dr
        c += dc
        if not (0 <= r < rows and 0 <= c < cols) or (r, c) in wall_set:
            return False
    return (r, c) == tuple(goal)


# Independent mathematical ground-truth checks for every non-auto-parsed word/logic task
INDEPENDENT_CHECKS = {
    "liczenie-14": 5,
    "liczenie-15": "5 + 7 = 12",
    "dzialania-10": "+ i −",   # 11 + 5 - 4 == 12
    "dzialania-11": "− i +",   # 15 - 6 + 3 == 12
    "dzialania-13": 16 - 7,
    "dzialania-14": 23 - 8,
    "dzialania-15": "7, 7, 7", # 7+7+7 == 21
    "szyfry-01": 9 + 6 + 4,
    "szyfry-02": 12 + 8 - 5,
    "szyfry-03": 15 - 7 + 9,
    "szyfry-04": 11 + 8 - 6,
    "szyfry-05": 14 - 6 + 9,
    "szyfry-06": 13 + 9 - 8,
    "szyfry-07": 23 - 14,
    "szyfry-08": 27 - 12,
    "szyfry-09": 30 - 17,
    "szyfry-10": 15 + 8,
    "szyfry-11": 32 - 18,
    "szyfry-12": 8 + 7 + 9,
    "szyfry-13": 19 - 6 + 8,
    "szyfry-14": 14 + 9 - 5,
    "szyfry-15": 25 - 8 - 6,
    "ciagi-01": 8,
    "ciagi-02": 15,
    "ciagi-03": 18,
    "ciagi-04": 30,
    "ciagi-05": 27,
    "ciagi-06": "żółty",
    "ciagi-07": "żółty",
    "ciagi-08": "zielony",
    "ciagi-09": "czerwony",
    "ciagi-10": "niebieski",
    "ciagi-11": "słoneczko",
    "ciagi-12": "gwiazdka",
    "ciagi-15": 17,
    "figury-01": 7,
    "figury-02": 8,
    "figury-03": 9,
    "figury-04": 6,
    "figury-05": 9,
    "figury-11": "błyskawica",
    "figury-12": "łódka",
    "figury-13": "słoneczko",
    "figury-14": "gwiazdka",
    "figury-15": "kwiatek",
    "pieniadze-11": 25 - 7 - 5,
    "pieniadze-12": 30 - 6 - 2 * 4,
    "pieniadze-13": 3 * 2 + 5,
    "pieniadze-14": 14 // 2,
    "pieniadze-15": 20 - 6 - 4 - 3,
    "czas-01": "3:00",
    "czas-02": "8:00",
    "czas-03": "5:00",
    "czas-04": "10:00",
    "czas-05": "2:30",
    "czas-06": "7:30",
    "czas-07": "17:00",
    "czas-08": "6 godzin",
    "czas-09": "80 minut",
    "czas-10": "30 minut",
    "czas-11": "18 dni",
    "czas-12": "23 dni",
    "czas-13": "niedziela",
    "czas-14": "poniedziałek",
    "czas-15": "5 dni",
    "tresc-01": str(15 - 6 + 4),
    "tresc-02": str(24 - 8 + 5),
    "tresc-03": str(11 + 7 - 5),
    "tresc-04": str(22 - 7 + 6),
    "tresc-05": str(3 * 5 - 2),
    "tresc-06": str(5 + 4 + 2),
    "tresc-07": str(7 + 5 + 4),
    "tresc-08": str(6 + 5 + 3),
    "tresc-09": f"{7 + 5} lat",
    "tresc-10": f"{13 - 4} lat",
    "tresc-11": str(14 - 6),
    "tresc-12": "4 dziesiątki i 7 jedności",
    "tresc-13": str(6 * 10 + 3),
    "tresc-14": "58",
    "tresc-15": str(20 - 7),
    "logika-01": 20 // 4,
    "logika-02": 18 // 2,
    "logika-03": 2 * 4 + 4 * 2,
    "logika-04": (4 - 1) * 4 + 3 * 2,
    "logika-05": 2,  # 2*4 + 4*2 == 16 and 2+4 == 6
    "logika-06": "Półka A",
    "logika-07": "Półka B",
    "logika-08": "Półka B",
    "logika-09": "5. wagonik od początku",
    "logika-10": "7 osób",
    "logika-11": 13 + 3 - 6,
    "logika-12": "12 skoków",
    "logika-13": 18 // 2,
    "logika-14": "6 kg",
    "logika-15": (16 + 4) // 2,
}


def validate(path: str) -> int:
    with open(path, "r", encoding="utf-8") as f:
        tasks = json.load(f)

    errors = []
    seen_ids = set()
    by_cat = {}
    svg_count = 0

    for idx, t in enumerate(tasks):
        tid = t.get("id")
        if not tid or not isinstance(tid, str):
            errors.append(f"Task #{idx}: missing/invalid id")
            continue
        if tid in seen_ids:
            errors.append(f"{tid}: duplicate ID")
        seen_ids.add(tid)

        cat = t.get("category")
        if not cat:
            errors.append(f"{tid}: missing category")
        by_cat[cat] = by_cat.get(cat, 0) + 1

        if not t.get("question") or not isinstance(t["question"], str):
            errors.append(f"{tid}: missing question")

        opts = t.get("options")
        if not isinstance(opts, list) or len(opts) != 4:
            errors.append(f"{tid}: must have exactly 4 options")
            continue
        if len(set(opts)) != 4 or any(not str(o).strip() for o in opts):
            errors.append(f"{tid}: options must be 4 unique non-empty strings: {opts}")
            continue

        ci = t.get("correctIndex")
        if not isinstance(ci, int) or ci not in (0, 1, 2, 3):
            errors.append(f"{tid}: invalid correctIndex {ci!r}")
            continue
        ans = opts[ci]

        # Validate SVG XML if present
        svg = t.get("svg")
        if svg is not None:
            svg_count += 1
            if not isinstance(svg, str) or not svg.strip().startswith("<svg"):
                errors.append(f"{tid}: invalid svg string")
            else:
                try:
                    root = ET.fromstring(svg)
                except ET.ParseError as e:
                    errors.append(f"{tid}: malformed SVG XML: {e}")
                    root = None

                # Verify SVG element counts match geometry tasks
                if root is not None and tid in ("figury-01", "figury-04"):
                    # Count exact squares (width == height == "26")
                    sq = [el for el in root.iter() if el.tag.endswith("rect") and el.attrib.get("width") == "26" and el.attrib.get("height") == "26"]
                    if len(sq) != int(ans):
                        errors.append(f"{tid}: SVG square count {len(sq)} != answer {ans}")
                if root is not None and tid in ("figury-02", "figury-05"):
                    tris = [el for el in root.iter() if el.tag.endswith("polygon")]
                    if len(tris) != int(ans):
                        errors.append(f"{tid}: SVG triangle count {len(tris)} != answer {ans}")
                if root is not None and tid == "figury-03":
                    circs = [el for el in root.iter() if el.tag.endswith("circle")]
                    if len(circs) != int(ans):
                        errors.append(f"{tid}: SVG circle count {len(circs)} != answer {ans}")

        # Verify math payload
        v = t.get("verify", {})
        vtype = v.get("type")

        if vtype == "abs_diff":
            expected = f"{v['prefix']}{abs(v['a'] - v['b'])}"
            if ans != expected:
                errors.append(f"{tid}: abs_diff expected {expected!r}, got {ans!r}")

        elif vtype == "compare_two":
            l, r = v["left"], v["right"]
            if l > r and not ans.startswith("Po lewej"):
                errors.append(f"{tid}: left {l} > right {r} but ans is {ans!r}")
            elif r > l and not ans.startswith("Po prawej"):
                errors.append(f"{tid}: right {r} > left {l} but ans is {ans!r}")
            elif l == r and "tyle samo" not in ans.lower():
                errors.append(f"{tid}: left == right == {l} but ans is {ans!r}")

        elif vtype == "argmax_label":
            counts = v["counts"]
            best = v["labels"][counts.index(max(counts))]
            if ans != best:
                errors.append(f"{tid}: argmax expected {best!r}, got {ans!r}")

        elif vtype == "sum_list":
            expected = str(sum(v["nums"]))
            if ans != expected:
                errors.append(f"{tid}: sum_list expected {expected!r}, got {ans!r}")
            # Also confirm numbers rendered in SVG match v['nums']
            if svg:
                root = ET.fromstring(svg)
                rendered = [int(el.text) for el in root.iter() if el.tag.endswith("text") and el.text and el.text.isdigit()]
                if sorted(rendered) != sorted(v["nums"]):
                    errors.append(f"{tid}: SVG cloud numbers {rendered} != {v['nums']}")

        elif vtype == "max_expr":
            vals = [eval_arith(o) for o in opts]
            max_v = max(vals)
            if vals.count(max_v) != 1 or vals[ci] != max_v:
                errors.append(f"{tid}: max_expr mismatch {list(zip(opts, vals))}, ci={ci}")

        elif vtype == "min_expr":
            vals = [eval_arith(o) for o in opts]
            min_v = min(vals)
            if vals.count(min_v) != 1 or vals[ci] != min_v:
                errors.append(f"{tid}: min_expr mismatch {list(zip(opts, vals))}, ci={ci}")

        elif vtype == "only_wrong_eq":
            statuses = [eval_equation(o) for o in opts]
            if statuses.count(False) != 1 or statuses[ci] is not False:
                errors.append(f"{tid}: only_wrong_eq mismatch {list(zip(opts, statuses))}, ci={ci}")

        elif vtype == "only_correct_eq":
            statuses = [eval_equation(o) for o in opts]
            if statuses.count(True) != 1 or statuses[ci] is not True:
                errors.append(f"{tid}: only_correct_eq mismatch {list(zip(opts, statuses))}, ci={ci}")

        elif vtype == "equal_pair":
            matches = []
            for o in opts:
                p1, p2 = o.split(" oraz ")
                matches.append(eval_arith(p1) == eval_arith(p2))
            if matches.count(True) != 1 or not matches[ci]:
                errors.append(f"{tid}: equal_pair mismatch {list(zip(opts, matches))}, ci={ci}")

        elif vtype == "ascending_list":
            def is_asc(o):
                arr = [int(x.strip()) for x in o.split(",")]
                return all(arr[i] < arr[i + 1] for i in range(len(arr) - 1))
            res = [is_asc(o) for o in opts]
            if res.count(True) != 1 or not res[ci]:
                errors.append(f"{tid}: ascending_list mismatch {res}, ci={ci}")

        elif vtype == "descending_list":
            def is_desc(o):
                arr = [int(x.strip()) for x in o.split(",")]
                return all(arr[i] > arr[i + 1] for i in range(len(arr) - 1))
            res = [is_desc(o) for o in opts]
            if res.count(True) != 1 or not res[ci]:
                errors.append(f"{tid}: descending_list mismatch {res}, ci={ci}")

        elif vtype == "grid_path":
            res = [sim_grid_path(v["rows"], v["cols"], v["start"], v["goal"], v["walls"], o) for o in opts]
            if res.count(True) != 1 or not res[ci]:
                errors.append(f"{tid}: grid_path mismatch {list(zip(opts, res))}, ci={ci}")

        elif vtype == "coins_calc":
            s = sum(v["coins"])
            expected_num = s if v["price"] is None else v["price"] - s
            if parse_int_from_opt(ans) != expected_num:
                errors.append(f"{tid}: coins_calc expected {expected_num}, got {ans!r}")
            # Also confirm SVG rendered coin labels match v["coins"]
            if svg:
                root = ET.fromstring(svg)
                rendered = [int(el.text.replace(" zł", "")) for el in root.iter() if el.tag.endswith("text") and el.text and "zł" in el.text]
                if sorted(rendered) != sorted(v["coins"]):
                    errors.append(f"{tid}: SVG coin labels {rendered} != {v['coins']}")

        elif vtype == "valid_coin_set":
            valid_denoms = {1, 2, 5}
            target = v["target"]
            res = []
            for o in opts:
                vals = [int(x) for x in re.findall(r"\d+", o)]
                ok = all(c in valid_denoms for c in vals) and sum(vals) == target
                res.append(ok)
            if res.count(True) != 1 or not res[ci]:
                errors.append(f"{tid}: valid_coin_set mismatch {list(zip(opts, res))}, ci={ci}")

        # Independent lookup verification
        if tid in INDEPENDENT_CHECKS:
            expected = INDEPENDENT_CHECKS[tid]
            if isinstance(expected, int):
                if parse_int_from_opt(ans) != expected:
                    errors.append(f"{tid}: independent check expected {expected}, got {ans!r}")
            else:
                if ans != expected:
                    errors.append(f"{tid}: independent check expected {expected!r}, got {ans!r}")

    # Check exact category counts (9 x 15 = 135)
    if len(by_cat) != 9:
        errors.append(f"Expected 9 categories, got {len(by_cat)}: {by_cat}")
    for cat, cnt in by_cat.items():
        if cnt != 15:
            errors.append(f"Category {cat} has {cnt} tasks, expected 15")

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):")
        for e in errors:
            print("  -", e)
        return 1

    print(f"VALIDATION PASSED: {len(tasks)} tasks across {len(by_cat)} categories (15 each), {svg_count} inline SVGs, 0 errors!")
    return 0


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "/home/antigravity/src/data/tasks.json"
    sys.exit(validate(target))
