#!/usr/bin/env python3
"""
Deterministic generator for 135 original Fenek (Klasa I) math tasks
(9 categories x 15 tasks each), with clean inline SVG illustrations
whose rendered elements strictly match the mathematical ground truth.
"""

import json
import math
import os
import random

RNG = random.Random(20261227)


def shuffle_options(correct_val, distractors):
    """Return (options_list, correct_index) with 4 unique options in shuffled order."""
    opts = [str(correct_val)] + [str(d) for d in distractors]
    assert len(opts) == 4, f"Expected 4 options, got {opts}"
    assert len(set(opts)) == 4, f"Duplicate options detected: {opts}"
    indices = [0, 1, 2, 3]
    RNG.shuffle(indices)
    shuffled = [opts[i] for i in indices]
    correct_index = shuffled.index(str(correct_val))
    return shuffled, correct_index


# =============================================================================
# SVG HELPERS (crisp, high-contrast, kid-friendly, mobile-responsive)
# =============================================================================

def svg_wrap(body, w=360, h=150, bg="#FFFDF7"):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="100%" role="img" aria-label="Ilustracja do zadania" '
        f'style="display:block;max-height:190px;margin:0 auto;">'
        f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="14" '
        f'fill="{bg}" stroke="#E2E8F0" stroke-width="2"/>'
        f'{body}</svg>'
    )


def icon_svg(kind, cx, cy, size=14):
    s = size
    if kind == "star":
        pts = []
        for i in range(10):
            r = s if i % 2 == 0 else s * 0.45
            ang = math.radians(-90 + i * 36)
            pts.append(f"{cx + r*math.cos(ang):.1f},{cy + r*math.sin(ang):.1f}")
        return f'<polygon points="{" ".join(pts)}" fill="#FACC15" stroke="#B45309" stroke-width="1.8" stroke-linejoin="round"/>'
    if kind == "heart":
        return (
            f'<path d="M {cx} {cy+s*0.85:.1f} '
            f'C {cx-s*1.2:.1f} {cy+s*0.1:.1f}, {cx-s*1.1:.1f} {cy-s*0.9:.1f}, {cx} {cy-s*0.35:.1f} '
            f'C {cx+s*1.1:.1f} {cy-s*0.9:.1f}, {cx+s*1.2:.1f} {cy+s*0.1:.1f}, {cx} {cy+s*0.85:.1f} Z" '
            f'fill="#F43F5E" stroke="#9F1239" stroke-width="1.8"/>'
        )
    if kind == "apple":
        return (
            f'<circle cx="{cx}" cy="{cy+2}" r="{s*0.78:.1f}" fill="#EF4444" stroke="#991B1B" stroke-width="1.8"/>'
            f'<path d="M {cx} {cy-s*0.55:.1f} Q {cx+3} {cy-s*1.05:.1f} {cx+6} {cy-s*0.95:.1f}" fill="none" stroke="#78350F" stroke-width="2.2" stroke-linecap="round"/>'
            f'<ellipse cx="{cx+5}" cy="{cy-s*0.72:.1f}" rx="{s*0.32:.1f}" ry="{s*0.18:.1f}" fill="#22C55E" stroke="#15803D" stroke-width="1.2"/>'
        )
    if kind == "pear":
        return (
            f'<path d="M {cx} {cy-s*0.75:.1f} C {cx+s*0.45:.1f} {cy-s*0.7:.1f}, {cx+s*0.85:.1f} {cy+s*0.15:.1f}, {cx+s*0.7:.1f} {cy+s*0.65:.1f} '
            f'C {cx+s*0.55:.1f} {cy+s*0.95:.1f}, {cx-s*0.55:.1f} {cy+s*0.95:.1f}, {cx-s*0.7:.1f} {cy+s*0.65:.1f} '
            f'C {cx-s*0.85:.1f} {cy+s*0.15:.1f}, {cx-s*0.45:.1f} {cy-s*0.7:.1f}, {cx} {cy-s*0.75:.1f} Z" '
            f'fill="#A3E635" stroke="#4D7C0F" stroke-width="1.8"/>'
            f'<line x1="{cx}" y1="{cy-s*0.75:.1f}" x2="{cx+2}" y2="{cy-s*1.05:.1f}" stroke="#78350F" stroke-width="2" stroke-linecap="round"/>'
        )
    if kind == "tree":
        return (
            f'<rect x="{cx-3}" y="{cy+s*0.45:.1f}" width="6" height="{s*0.5:.1f}" fill="#92400E"/>'
            f'<polygon points="{cx},{cy-s*0.95:.1f} {cx-s*0.85:.1f},{cy+s*0.5:.1f} {cx+s*0.85:.1f},{cy+s*0.5:.1f}" '
            f'fill="#22C55E" stroke="#15803D" stroke-width="1.8" stroke-linejoin="round"/>'
        )
    if kind == "sun":
        rays = []
        for i in range(8):
            a = math.radians(i * 45)
            rays.append(
                f'<line x1="{cx+s*0.68*math.cos(a):.1f}" y1="{cy+s*0.68*math.sin(a):.1f}" '
                f'x2="{cx+s*1.02*math.cos(a):.1f}" y2="{cy+s*1.02*math.sin(a):.1f}" '
                f'stroke="#F59E0B" stroke-width="2.2" stroke-linecap="round"/>'
            )
        return "".join(rays) + f'<circle cx="{cx}" cy="{cy}" r="{s*0.52:.1f}" fill="#FDE047" stroke="#D97706" stroke-width="1.8"/>'
    if kind == "cloud":
        return (
            f'<path d="M {cx-s*0.7:.1f} {cy+s*0.4:.1f} '
            f'A {s*0.4:.1f} {s*0.4:.1f} 0 0 1 {cx-s*0.45:.1f} {cy-s*0.3:.1f} '
            f'A {s*0.5:.1f} {s*0.5:.1f} 0 0 1 {cx+s*0.45:.1f} {cy-s*0.25:.1f} '
            f'A {s*0.38:.1f} {s*0.38:.1f} 0 0 1 {cx+s*0.72:.1f} {cy+s*0.4:.1f} Z" '
            f'fill="#93C5FD" stroke="#1D4ED8" stroke-width="1.8"/>'
        )
    if kind == "flower":
        petals = []
        for i in range(5):
            a = math.radians(-90 + i * 72)
            petals.append(
                f'<circle cx="{cx+s*0.52*math.cos(a):.1f}" cy="{cy+s*0.52*math.sin(a):.1f}" '
                f'r="{s*0.36:.1f}" fill="#F472B6" stroke="#BE185D" stroke-width="1.4"/>'
            )
        return "".join(petals) + f'<circle cx="{cx}" cy="{cy}" r="{s*0.32:.1f}" fill="#FDE047" stroke="#B45309" stroke-width="1.4"/>'
    if kind == "triangle":
        return (
            f'<polygon points="{cx},{cy-s*0.85:.1f} {cx-s*0.88:.1f},{cy+s*0.75:.1f} {cx+s*0.88:.1f},{cy+s*0.75:.1f}" '
            f'fill="#38BDF8" stroke="#0369A1" stroke-width="1.8" stroke-linejoin="round"/>'
        )
    if kind == "square":
        return (
            f'<rect x="{cx-s*0.72:.1f}" y="{cy-s*0.72:.1f}" width="{s*1.44:.1f}" height="{s*1.44:.1f}" '
            f'rx="2" fill="#A78BFA" stroke="#5B21B6" stroke-width="1.8"/>'
        )
    if kind == "diamond":
        return (
            f'<polygon points="{cx},{cy-s*0.9:.1f} {cx+s*0.78:.1f},{cy} {cx},{cy+s*0.9:.1f} {cx-s*0.78:.1f},{cy}" '
            f'fill="#2DD4BF" stroke="#0F766E" stroke-width="1.8" stroke-linejoin="round"/>'
        )
    if kind == "moon":
        return (
            f'<path d="M {cx+s*0.3:.1f} {cy-s*0.8:.1f} '
            f'A {s*0.82:.1f} {s*0.82:.1f} 0 1 0 {cx+s*0.3:.1f} {cy+s*0.8:.1f} '
            f'A {s*0.62:.1f} {s*0.62:.1f} 0 1 1 {cx+s*0.3:.1f} {cy-s*0.8:.1f} Z" '
            f'fill="#818CF8" stroke="#3730A3" stroke-width="1.8"/>'
        )
    if kind == "bolt":
        return (
            f'<polygon points="{cx+s*0.15:.1f},{cy-s*0.9:.1f} {cx-s*0.55:.1f},{cy+s*0.05:.1f} '
            f'{cx+s*0.02:.1f},{cy+s*0.05:.1f} {cx-s*0.2:.1f},{cy+s*0.9:.1f} '
            f'{cx+s*0.6:.1f},{cy-s*0.1:.1f} {cx+s*0.02:.1f},{cy-s*0.1:.1f}" '
            f'fill="#FBBF24" stroke="#B45309" stroke-width="1.6" stroke-linejoin="round"/>'
        )
    if kind == "candy":
        return (
            f'<polygon points="{cx-s*0.95:.1f},{cy-s*0.45:.1f} {cx-s*0.5:.1f},{cy} {cx-s*0.95:.1f},{cy+s*0.45:.1f}" fill="#FB7185" stroke="#9F1239" stroke-width="1.4"/>'
            f'<polygon points="{cx+s*0.95:.1f},{cy-s*0.45:.1f} {cx+s*0.5:.1f},{cy} {cx+s*0.95:.1f},{cy+s*0.45:.1f}" fill="#FB7185" stroke="#9F1239" stroke-width="1.4"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{s*0.56:.1f}" ry="{s*0.44:.1f}" fill="#FDA4AF" stroke="#9F1239" stroke-width="1.8"/>'
        )
    if kind == "ball_orange":
        return f'<circle cx="{cx}" cy="{cy}" r="{s*0.75:.1f}" fill="#FB923C" stroke="#C2410C" stroke-width="1.8"/>'
    if kind == "ball_purple":
        return f'<circle cx="{cx}" cy="{cy}" r="{s*0.75:.1f}" fill="#C084FC" stroke="#6B21A8" stroke-width="1.8"/>'
    if kind == "leaf":
        return (
            f'<path d="M {cx-s*0.75:.1f} {cy+s*0.65:.1f} Q {cx-s*0.65:.1f} {cy-s*0.85:.1f} {cx+s*0.78:.1f} {cy-s*0.7:.1f} '
            f'Q {cx+s*0.65:.1f} {cy+s*0.75:.1f} {cx-s*0.75:.1f} {cy+s*0.65:.1f} Z" '
            f'fill="#4ADE80" stroke="#15803D" stroke-width="1.8"/>'
            f'<line x1="{cx-s*0.75:.1f}" y1="{cy+s*0.65:.1f}" x2="{cx+s*0.45:.1f}" y2="{cy-s*0.4:.1f}" stroke="#15803D" stroke-width="1.5"/>'
        )
    if kind == "boat":
        return (
            f'<polygon points="{cx-s*0.85:.1f},{cy+s*0.2:.1f} {cx+s*0.85:.1f},{cy+s*0.2:.1f} {cx+s*0.55:.1f},{cy+s*0.75:.1f} {cx-s*0.55:.1f},{cy+s*0.75:.1f}" '
            f'fill="#F97316" stroke="#9A3412" stroke-width="1.6"/>'
            f'<polygon points="{cx},{cy-s*0.85:.1f} {cx},{cy+s*0.12:.1f} {cx+s*0.72:.1f},{cy+s*0.12:.1f}" fill="#FFFFFF" stroke="#1E3A8A" stroke-width="1.6"/>'
        )
    if kind == "bee":
        return (
            f'<ellipse cx="{cx-4}" cy="{cy-s*0.55:.1f}" rx="5" ry="7" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.2"/>'
            f'<ellipse cx="{cx+4}" cy="{cy-s*0.55:.1f}" rx="5" ry="7" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.2"/>'
            f'<ellipse cx="{cx}" cy="{cy+2}" rx="{s*0.75:.1f}" ry="{s*0.52:.1f}" fill="#FACC15" stroke="#1E293B" stroke-width="1.8"/>'
            f'<line x1="{cx-3}" y1="{cy-s*0.38:.1f}" x2="{cx-3}" y2="{cy+s*0.55:.1f}" stroke="#1E293B" stroke-width="2.6"/>'
            f'<line x1="{cx+4}" y1="{cy-s*0.35:.1f}" x2="{cx+4}" y2="{cy+s*0.52:.1f}" stroke="#1E293B" stroke-width="2.6"/>'
        )
    raise ValueError(f"Unknown icon: {kind}")


def coin_svg(val, cx, cy, r=21):
    if val == 5:
        outer, inner, txt = "#CBD5E1", "#FDE047", "#1E293B"
    elif val == 2:
        outer, inner, txt = "#FDE047", "#E2E8F0", "#1E293B"
    else:
        outer, inner, txt = "#E2E8F0", "#F1F5F9", "#1E293B"
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{outer}" stroke="#64748B" stroke-width="2"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r*0.7:.1f}" fill="{inner}" stroke="#94A3B8" stroke-width="1.2"/>'
        f'<text x="{cx}" y="{cy+5}" text-anchor="middle" font-family="Nunito,sans-serif" '
        f'font-weight="800" font-size="13" fill="{txt}">{val} zł</text>'
    )


# =============================================================================
# CATEGORY 1: liczenie-i-porownywanie (15 SVG tasks)
# =============================================================================

def gen_cat1():
    tasks = []
    cat = "liczenie-i-porownywanie"
    label = "Liczenie i porównywanie"

    # 1-6: "O ile więcej/mniej jest X od Y?" (two rows of distinct crisp icons)
    diff_specs = [
        ("gwiazdek", "księżyców", "star", "moon", 9, 5, True),
        ("choinek", "gwiazdek", "tree", "star", 11, 7, True),
        ("jabłek", "gruszek", "apple", "pear", 6, 10, False),
        ("kwiatuszków", "słoneczek", "flower", "sun", 12, 7, True),
        ("chmurek", "serduszek", "cloud", "heart", 5, 11, False),
        ("listków", "jabłek", "leaf", "apple", 10, 4, True),
    ]
    for i, (n1, n2, ic1, ic2, c1, c2, ask_more) in enumerate(diff_specs, 1):
        diff = abs(c1 - c2)
        if ask_more:
            q = f"O ile więcej jest {n1} niż {n2}?"
            expl = f"Na rysunku jest {c1} {n1} i {c2} {n2}. {c1} − {c2} = {diff}."
        else:
            q = f"O ile mniej jest {n1} od {n2}?"
            expl = f"Na rysunku jest {c1} {n1} i {c2} {n2}. {c2} − {c1} = {diff}."

        # Place items cleanly in two visual rows (with slight playful offsets, zero overlap)
        items = [(ic1, k) for k in range(c1)] + [(ic2, k) for k in range(c2)]
        RNG.shuffle(items)
        cols = 8
        body = ""
        for idx, (ic, _) in enumerate(items):
            r = idx // cols
            c = idx % cols
            x = 34 + c * 42 + ((r % 2) * 8)
            y = 34 + r * 44
            body += icon_svg(ic, x, y, size=13)
        rows = math.ceil(len(items) / cols)
        h = max(110, rows * 44 + 26)
        svg = svg_wrap(body, 360, h)

        d_pool = [d for d in [diff - 2, diff - 1, diff + 1, diff + 2, diff + 3] if d > 0 and d != diff]
        distractors = [f"o {d}" for d in d_pool[:3]]
        opts, ci = shuffle_options(f"o {diff}", distractors)
        tasks.append({
            "id": f"liczenie-{i:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": q,
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": expl,
            "verify": {"type": "abs_diff", "a": c1, "b": c2, "prefix": "o "}
        })

    # 7-10: Two clouds of colorful balls — compare left vs right
    cloud_specs = [
        (11, 8, "Po lewej (o 3 więcej)", ["Po prawej (o 3 więcej)", "Po lewej (o 2 więcej)", "Jest tyle samo"]),
        (7, 11, "Po prawej (o 4 więcej)", ["Po lewej (o 4 więcej)", "Po prawej (o 3 więcej)", "Jest tyle samo"]),
        (9, 9, "Jest tyle samo (=)", ["Po lewej jest więcej", "Po prawej jest więcej", "Po prawej (o 1 więcej)"]),
        (13, 10, "Po lewej (o 3 więcej)", ["Po lewej (o 2 więcej)", "Po prawej (o 3 więcej)", "Jest tyle samo"]),
    ]
    colors = ["#EF4444", "#3B82F6", "#22C55E", "#F59E0B", "#EC4899", "#8B5CF6"]
    for idx_s, (left_n, right_n, ans, dists) in enumerate(cloud_specs, 7):
        body = (
            '<ellipse cx="95" cy="82" rx="82" ry="54" fill="#F8FAFC" stroke="#334155" stroke-width="2.5"/>'
            '<ellipse cx="265" cy="82" rx="82" ry="54" fill="#F8FAFC" stroke="#334155" stroke-width="2.5"/>'
            '<text x="95" y="20" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="800" font-size="13" fill="#475569">LEWY ZBIÓR</text>'
            '<text x="265" y="20" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="800" font-size="13" fill="#475569">PRAWY ZBIÓR</text>'
        )
        # Fixed non-overlapping grid positions inside each ellipse (up to 14 dots)
        rel_pts = [
            (-48, -18), (-16, -24), (16, -24), (48, -18),
            (-54, 6), (-22, 2), (10, 2), (42, 6),
            (-40, 28), (-8, 28), (24, 28), (52, 22),
            (-26, -38), (26, -38)
        ]
        for k in range(left_n):
            dx, dy = rel_pts[k]
            col = colors[k % len(colors)]
            body += f'<circle cx="{95+dx}" cy="{82+dy}" r="8" fill="{col}" stroke="#1E293B" stroke-width="1.3"/>'
        for k in range(right_n):
            dx, dy = rel_pts[k]
            col = colors[(k + 2) % len(colors)]
            body += f'<circle cx="{265+dx}" cy="{82+dy}" r="8" fill="{col}" stroke="#1E293B" stroke-width="1.3"/>'
        svg = svg_wrap(body, 360, 150)
        opts, ci = shuffle_options(ans, dists)
        expl = f"W lewym zbiorze jest {left_n} kulek, a w prawym {right_n} kulek."
        tasks.append({
            "id": f"liczenie-{idx_s:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": "Gdzie jest więcej kolorowych kulek?",
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": expl,
            "verify": {"type": "compare_two", "left": left_n, "right": right_n}
        })

    # 11-13: 4 labeled boxes (A, B, C, D) — "W którym zbiorze jest najwięcej..."
    box_specs = [
        ("piłek", "ball_orange", [6, 8, 5, 7], 1),
        ("gwiazdek", "star", [7, 6, 9, 8], 2),
        ("serduszek", "heart", [5, 7, 6, 8], 3),
    ]
    labels_abcd = ["Zbiór A", "Zbiór B", "Zbiór C", "Zbiór D"]
    for idx_b, (item_pl, ic, counts, win_idx) in enumerate(box_specs, 11):
        body = ""
        coords = [(14, 14), (186, 14), (14, 88), (186, 88)]
        for bi, (bx, by) in enumerate(coords):
            body += (
                f'<rect x="{bx}" y="{by}" width="160" height="66" rx="10" fill="#FFFFFF" stroke="#64748B" stroke-width="2"/>'
                f'<rect x="{bx}" y="{by}" width="26" height="22" rx="6" fill="#1E3A8A"/>'
                f'<text x="{bx+13}" y="{by+15}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="800" font-size="13" fill="#FFFFFF">{chr(65+bi)}</text>'
            )
            cnt = counts[bi]
            for k in range(cnt):
                r = k // 5
                c = k % 5
                ix = bx + 38 + c * 26
                iy = by + 20 + r * 28
                body += icon_svg(ic, ix, iy, size=9.5)
        svg = svg_wrap(body, 360, 166)
        ans = labels_abcd[win_idx]
        dists = [l for j, l in enumerate(labels_abcd) if j != win_idx]
        opts, ci = shuffle_options(ans, dists)
        tasks.append({
            "id": f"liczenie-{idx_b:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": f"W którym zbiorze jest najwięcej {item_pl}?",
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": f"{ans} ma najwięcej {item_pl} ({counts[win_idx]}).",
            "verify": {"type": "argmax_label", "counts": counts, "labels": labels_abcd}
        })

    # 14-15: Matching pairs / visual addition
    # 14: Counting pairs of colorful mittens/socks (exact pairs rendered)
    pair_colors = ["#EF4444", "#3B82F6", "#22C55E", "#F59E0B", "#A855F7"]
    num_pairs = 5
    singles = ["#06B6D4", "#EC4899"]  # 2 unmatched single socks!
    socks = []
    for col in pair_colors:
        socks.extend([col, col])
    socks.extend(singles)
    RNG.shuffle(socks)
    body = ""
    for idx_s, col in enumerate(socks):
        r = idx_s // 6
        c = idx_s % 6
        x = 38 + c * 56
        y = 40 + r * 62
        # Cute sock shape
        body += (
            f'<g transform="translate({x},{y})">'
            f'<path d="M -8 -18 L 6 -18 L 6 4 L 16 10 A 7 7 0 0 1 10 22 L -8 14 Z" '
            f'fill="#FFFFFF" stroke="#334155" stroke-width="2" stroke-linejoin="round"/>'
            f'<rect x="-8" y="-18" width="14" height="7" fill="{col}"/>'
            f'<circle cx="11" cy="15" r="5" fill="{col}"/>'
            f'</g>'
        )
    svg14 = svg_wrap(body, 360, 144)
    opts14, ci14 = shuffle_options(str(num_pairs), ["4", "6", "7"])
    tasks.append({
        "id": "liczenie-14",
        "category": cat,
        "categoryLabel": label,
        "question": "Ile pełnych par jednakowych skarpetek jest na rysunku?",
        "svg": svg14,
        "options": opts14,
        "correctIndex": ci14,
        "explanation": "Jest 5 par skarpetek tego samego koloru (oraz 2 pojedyncze bez pary).",
        "verify": {"type": "exact_int", "value": num_pairs}
    })

    # 15: Match equation to visual drawing (like Jesień 2024 zad 3)
    left_cnt, right_cnt = 5, 7
    body15 = ""
    for k in range(left_cnt):
        body15 += icon_svg("leaf", 28 + k * 28, 56, size=12)
    body15 += '<text x="172" y="64" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="26" fill="#1E293B">+</text>'
    for k in range(right_cnt):
        body15 += icon_svg("apple", 198 + (k % 4) * 34, 38 if k < 4 else 74, size=11)
    svg15 = svg_wrap(body15, 360, 110)
    opts15, ci15 = shuffle_options("5 + 7 = 12", ["4 + 7 = 11", "5 + 6 = 11", "7 − 5 = 2"])
    tasks.append({
        "id": "liczenie-15",
        "category": cat,
        "categoryLabel": label,
        "question": "Które działanie pasuje do rysunku?",
        "svg": svg15,
        "options": opts15,
        "correctIndex": ci15,
        "explanation": "Po lewej jest 5 listków, a po prawej 7 jabłek. Razem: 5 + 7 = 12.",
        "verify": {"type": "exact_str", "value": "5 + 7 = 12"}
    })

    return tasks


# =============================================================================
# CATEGORY 2: dzialania-i-rachunki (15 tasks, 5 with number-cloud SVG)
# =============================================================================

def gen_cat2():
    tasks = []
    cat = "dzialania-i-rachunki"
    label = "Działania i rachunki"

    # 1-5: Sum all numbers in a colorful cloud (signature Fenek task!)
    clouds = [
        ([7, 3, 5, 4, 2], "Policz sumę wszystkich liczb w chmurce."),
        ([8, 4, 6, 3, 5], "Dodaj wszystkie liczby w zbiorze i zaznacz wynik."),
        ([9, 2, 7, 5, 4, 3], "Zsumuj wszystkie liczby zapisane w chmurce."),
        ([6, 8, 5, 7, 2, 6], "Dodaj wszystkie liczby ze zbioru."),
        ([4, 9, 3, 8, 6, 5], "Jaka jest suma wszystkich liczb na rysunku?"),
    ]
    num_colors = ["#DC2626", "#2563EB", "#16A34A", "#D97706", "#9333EA", "#0891B2"]
    for i, (nums, q) in enumerate(clouds, 1):
        total = sum(nums)
        body = (
            '<path d="M 55 112 C 24 112, 18 72, 46 56 C 48 24, 95 16, 130 30 '
            'C 155 12, 215 12, 238 30 C 276 18, 322 32, 318 62 '
            'C 344 76, 336 114, 304 114 Z" '
            'fill="#F0F9FF" stroke="#0284C7" stroke-width="2.6"/>'
        )
        positions = [
            (92, 66), (144, 52), (196, 74), (248, 54), (288, 86), (138, 96)
        ]
        for k, n in enumerate(nums):
            px, py = positions[k]
            col = num_colors[k % len(num_colors)]
            body += (
                f'<text x="{px}" y="{py}" text-anchor="middle" font-family="Nunito,sans-serif" '
                f'font-weight="900" font-size="28" fill="{col}">{n}</text>'
            )
        svg = svg_wrap(body, 360, 130)
        opts, ci = shuffle_options(str(total), [str(total - 2), str(total - 1), str(total + 2)])
        tasks.append({
            "id": f"dzialania-{i:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": q,
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": " + ".join(map(str, nums)) + f" = {total}.",
            "verify": {"type": "sum_list", "nums": nums}
        })

    # 6-7: Largest / smallest result
    opts6, ci6 = shuffle_options("9 + 8", ["19 − 4", "8 + 7", "20 − 6"])
    tasks.append({
        "id": "dzialania-06",
        "category": cat,
        "categoryLabel": label,
        "question": "Które działanie daje największy wynik?",
        "svg": None,
        "options": opts6,
        "correctIndex": ci6,
        "explanation": "9 + 8 = 17, a pozostałe wyniki to 15, 15 i 14.",
        "verify": {"type": "max_expr"}
    })

    opts7, ci7 = shuffle_options("16 − 7", ["7 + 5", "18 − 7", "6 + 4"])
    tasks.append({
        "id": "dzialania-07",
        "category": cat,
        "categoryLabel": label,
        "question": "Które działanie daje najmniejszy wynik?",
        "svg": None,
        "options": opts7,
        "correctIndex": ci7,
        "explanation": "16 − 7 = 9, a pozostałe wyniki to 12, 11 i 10.",
        "verify": {"type": "min_expr"}
    })

    # 8-9: Which equation is WRONG / CORRECT
    opts8, ci8 = shuffle_options("8 + 7 = 16", ["9 + 6 = 15", "17 − 8 = 9", "12 + 5 = 17"])
    tasks.append({
        "id": "dzialania-08",
        "category": cat,
        "categoryLabel": label,
        "question": "Które działanie jest błędne?",
        "svg": None,
        "options": opts8,
        "correctIndex": ci8,
        "explanation": "8 + 7 = 15, a nie 16.",
        "verify": {"type": "only_wrong_eq"}
    })

    opts9, ci9 = shuffle_options("18 − 5 + 3 = 16", ["14 + 7 = 22", "23 − 6 = 16", "9 + 8 − 2 = 14"])
    tasks.append({
        "id": "dzialania-09",
        "category": cat,
        "categoryLabel": label,
        "question": "Które działanie zostało wykonane poprawnie?",
        "svg": None,
        "options": opts9,
        "correctIndex": ci9,
        "explanation": "18 − 5 = 13, a 13 + 3 = 16.",
        "verify": {"type": "only_correct_eq"}
    })

    # 10-11: Missing signs (+ / -)
    opts10, ci10 = shuffle_options("+ i −", ["+ i +", "− i +", "− i −"])
    tasks.append({
        "id": "dzialania-10",
        "category": cat,
        "categoryLabel": label,
        "question": "Jakie znaki trzeba wstawić w miejsca gwiazdek, aby działanie było poprawne?\n11 ★ 5 ★ 4 = 12",
        "svg": None,
        "options": opts10,
        "correctIndex": ci10,
        "explanation": "11 + 5 − 4 = 16 − 4 = 12.",
        "verify": {"type": "exact_str", "value": "+ i −"}
    })

    opts11, ci11 = shuffle_options("− i +", ["+ i +", "+ i −", "− i −"])
    tasks.append({
        "id": "dzialania-11",
        "category": cat,
        "categoryLabel": label,
        "question": "Jakie znaki trzeba wstawić w miejsca gwiazdek, aby działanie było poprawne?\n15 ★ 6 ★ 3 = 12",
        "svg": None,
        "options": opts11,
        "correctIndex": ci11,
        "explanation": "15 − 6 + 3 = 9 + 3 = 12.",
        "verify": {"type": "exact_str", "value": "− i +"}
    })

    # 12: Equivalent pair of expressions (like Jesień 2026 zad 17)
    opts12, ci12 = shuffle_options("13 + 5 oraz 20 − 2", ["14 + 3 oraz 20 − 4", "11 + 6 oraz 19 − 1", "12 + 4 oraz 20 − 5"])
    tasks.append({
        "id": "dzialania-12",
        "category": cat,
        "categoryLabel": label,
        "question": "W którym przykładzie oba działania dają taki sam wynik?",
        "svg": None,
        "options": opts12,
        "correctIndex": ci12,
        "explanation": "13 + 5 = 18 oraz 20 − 2 = 18.",
        "verify": {"type": "equal_pair"}
    })

    # 13: Fill the gap
    opts13, ci13 = shuffle_options("9", ["7", "8", "10"])
    tasks.append({
        "id": "dzialania-13",
        "category": cat,
        "categoryLabel": label,
        "question": "Jaka liczba powinna znaleźć się w pustym miejscu?\n7 + ___ = 16",
        "svg": None,
        "options": opts13,
        "correctIndex": ci13,
        "explanation": "16 − 7 = 9, więc 7 + 9 = 16.",
        "verify": {"type": "exact_int", "value": 9}
    })

    # 14: "Suma dwóch liczb wynosi 23..."
    opts14, ci14 = shuffle_options("15", ["14", "16", "13"])
    tasks.append({
        "id": "dzialania-14",
        "category": cat,
        "categoryLabel": label,
        "question": "Suma dwóch liczb wynosi 23. Jedna z tych liczb to 8. Jaka jest druga liczba?",
        "svg": None,
        "options": opts14,
        "correctIndex": ci14,
        "explanation": "23 − 8 = 15 (sprawdzenie: 15 + 8 = 23).",
        "verify": {"type": "exact_int", "value": 15}
    })

    # 15: Three equal numbers giving sum (like Jesień 2026 zad 18)
    opts15, ci15 = shuffle_options("7, 7, 7", ["6, 6, 6", "8, 8, 8", "5, 5, 5"])
    tasks.append({
        "id": "dzialania-15",
        "category": cat,
        "categoryLabel": label,
        "question": "Jakie trzy takie same liczby trzeba do siebie dodać, aby otrzymać 21?",
        "svg": None,
        "options": opts15,
        "correctIndex": ci15,
        "explanation": "7 + 7 + 7 = 21.",
        "verify": {"type": "exact_str", "value": "7, 7, 7"}
    })

    return tasks


# =============================================================================
# CATEGORY 3: szyfry-obrazkowe (15 SVG tasks)
# =============================================================================

def gen_cat3():
    tasks = []
    cat = "szyfry-obrazkowe"
    label = "Szyfry obrazkowe"

    # 1-6: Cipher table (4 icons -> values, compute icon expression)
    cipher_specs = [
        ([("star", 6), ("heart", 9), ("cloud", 4), ("apple", 7)], ("heart", "+", "star", "+", "cloud")),
        ([("flower", 12), ("sun", 5), ("bolt", 8), ("diamond", 6)], ("flower", "+", "bolt", "-", "sun")),
        ([("candy", 15), ("leaf", 7), ("moon", 9), ("star", 4)], ("candy", "-", "leaf", "+", "moon")),
        ([("apple", 11), ("pear", 8), ("heart", 6), ("cloud", 5)], ("apple", "+", "pear", "-", "heart")),
        ([("diamond", 14), ("bolt", 9), ("sun", 6), ("flower", 5)], ("diamond", "-", "sun", "+", "bolt")),
        ([("star", 13), ("candy", 8), ("moon", 5), ("leaf", 9)], ("star", "+", "leaf", "-", "candy")),
    ]
    for i, (legend, expr) in enumerate(cipher_specs, 1):
        val_map = dict(legend)
        s1, op1, s2, op2, s3 = expr
        res = val_map[s1] + (val_map[s2] if op1 == "+" else -val_map[s2])
        res = res + (val_map[s3] if op2 == "+" else -val_map[s3])

        # Draw legend table on top + equation on bottom
        body = ""
        cell_w = 78
        start_x = 24
        for idx_l, (ic, val) in enumerate(legend):
            x = start_x + idx_l * cell_w
            body += (
                f'<rect x="{x}" y="12" width="{cell_w}" height="38" fill="#F8FAFC" stroke="#64748B" stroke-width="1.8"/>'
                f'<rect x="{x}" y="50" width="{cell_w}" height="30" fill="#FFFFFF" stroke="#64748B" stroke-width="1.8"/>'
                + icon_svg(ic, x + cell_w / 2, 31, size=12)
                + f'<text x="{x+cell_w/2}" y="71" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="18" fill="#1E293B">{val}</text>'
            )
        # Equation row
        op1_txt = "+" if op1 == "+" else "−"
        op2_txt = "+" if op2 == "+" else "−"
        ey = 116
        body += icon_svg(s1, 66, ey, size=14)
        body += f'<text x="108" y="{ey+8}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="26" fill="#1E293B">{op1_txt}</text>'
        body += icon_svg(s2, 150, ey, size=14)
        body += f'<text x="192" y="{ey+8}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="26" fill="#1E293B">{op2_txt}</text>'
        body += icon_svg(s3, 234, ey, size=14)
        body += f'<text x="276" y="{ey+8}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="26" fill="#1E293B">=</text>'
        body += f'<rect x="298" y="{ey-18}" width="38" height="36" rx="8" fill="#FEF3C7" stroke="#D97706" stroke-width="2.2"/>'
        body += f'<text x="317" y="{ey+8}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="22" fill="#B45309">?</text>'
        svg = svg_wrap(body, 360, 152)

        d_cand = [d for d in [res - 2, res - 1, res + 1, res + 2, res + 3] if d > 0 and d != res]
        opts, ci = shuffle_options(str(res), [str(x) for x in d_cand[:3]])
        tasks.append({
            "id": f"szyfry-{i:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": "Rozszyfruj działanie z tabeli i wskaż poprawny wynik.",
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": f"{val_map[s1]} {op1_txt} {val_map[s2]} {op2_txt} {val_map[s3]} = {res}.",
            "verify": {"type": "exact_int", "value": res}
        })

    # 7-11: Hidden number under an icon in an equation
    eq_specs = [
        ("add_right", 14, "heart", 23, 9),      # 14 + ♥ = 23 -> 9
        ("add_left", "sun", 12, 27, 15),        # ☀ + 12 = 27 -> 15
        ("sub_right", 30, "flower", 17, 13),    # 30 - ✿ = 17 -> 13
        ("sub_left", "diamond", 8, 15, 23),     # ◆ - 8 = 15 -> 23
        ("add_right", 18, "star", 32, 14),      # 18 + ★ = 32 -> 14
    ]
    for idx_e, spec in enumerate(eq_specs, 7):
        kind = spec[0]
        ans = spec[4]
        ey = 56
        if kind == "add_right":
            a, ic, c = spec[1], spec[2], spec[3]
            assert a + ans == c
            body = (
                f'<text x="72" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">{a}</text>'
                f'<text x="122" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">+</text>'
                + icon_svg(ic, 174, ey, size=18)
                + f'<text x="226" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">=</text>'
                + f'<text x="280" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">{c}</text>'
            )
            expl = f"{a} + {ans} = {c}, więc pod obrazkiem kryje się {ans}."
        elif kind == "add_left":
            ic, b, c = spec[1], spec[2], spec[3]
            assert ans + b == c
            body = (
                icon_svg(ic, 74, ey, size=18)
                + f'<text x="126" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">+</text>'
                + f'<text x="176" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">{b}</text>'
                + f'<text x="226" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">=</text>'
                + f'<text x="280" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">{c}</text>'
            )
            expl = f"{ans} + {b} = {c}, więc pod obrazkiem kryje się {ans}."
        elif kind == "sub_right":
            a, ic, c = spec[1], spec[2], spec[3]
            assert a - ans == c
            body = (
                f'<text x="72" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">{a}</text>'
                f'<text x="122" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">−</text>'
                + icon_svg(ic, 174, ey, size=18)
                + f'<text x="226" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">=</text>'
                + f'<text x="280" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">{c}</text>'
            )
            expl = f"{a} − {ans} = {c}, więc pod obrazkiem kryje się {ans}."
        else:
            ic, b, c = spec[1], spec[2], spec[3]
            assert ans - b == c
            body = (
                icon_svg(ic, 74, ey, size=18)
                + f'<text x="126" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">−</text>'
                + f'<text x="176" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">{b}</text>'
                + f'<text x="226" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">=</text>'
                + f'<text x="280" y="{ey+10}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="30" fill="#1E293B">{c}</text>'
            )
            expl = f"{ans} − {b} = {c}, więc pod obrazkiem kryje się {ans}."

        svg = svg_wrap(body, 360, 110)
        d_pool = [d for d in [ans - 2, ans - 1, ans + 1, ans + 2] if d > 0 and d != ans]
        opts, ci = shuffle_options(str(ans), [str(x) for x in d_pool[:3]])
        tasks.append({
            "id": f"szyfry-{idx_e:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": "Jaka liczba ukryła się pod obrazkiem?",
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": expl,
            "verify": {"type": "exact_int", "value": ans}
        })

    # 12-15: Arrow chain graphs (like Wiosna 2024 zad 10, Jesień 2023 zad 12)
    chains = [
        (8, "+ 7", "+ 9", 24, "flower"),
        (19, "− 6", "+ 8", 21, "star"),
        (14, "+ 9", "− 5", 18, "sun"),
        (25, "− 8", "− 6", 11, "heart"),
    ]
    for idx_c, (start, s1, s2, ans, ic) in enumerate(chains, 12):
        op1, v1 = s1.split()
        op2, v2 = s2.split()
        mid = start + int(v1) if op1 == "+" else start - int(v1)
        end = mid + int(v2) if op2 == "+" else mid - int(v2)
        assert end == ans
        body = (
            '<defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
            '<path d="M 0 0 L 10 5 L 0 10 z" fill="#2563EB"/></marker></defs>'
            # Circles
            f'<circle cx="62" cy="86" r="28" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2.5"/>'
            f'<text x="62" y="95" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="24" fill="#1E293B">{start}</text>'
            f'<circle cx="180" cy="86" r="28" fill="#F8FAFC" stroke="#94A3B8" stroke-width="2.2" stroke-dasharray="5 3"/>'
            f'<text x="180" y="94" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="800" font-size="20" fill="#94A3B8">...</text>'
            f'<circle cx="298" cy="86" r="28" fill="#FEF3C7" stroke="#D97706" stroke-width="2.5"/>'
            + icon_svg(ic, 298, 86, size=16)
            # Curved arrows
            + '<path d="M 76 58 Q 121 18 164 56" fill="none" stroke="#2563EB" stroke-width="2.6" marker-end="url(#arr)"/>'
            + f'<text x="121" y="28" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="18" fill="#1D4ED8">{s1}</text>'
            + '<path d="M 194 58 Q 239 18 282 56" fill="none" stroke="#2563EB" stroke-width="2.6" marker-end="url(#arr)"/>'
            + f'<text x="239" y="28" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="18" fill="#1D4ED8">{s2}</text>'
        )
        svg = svg_wrap(body, 360, 130)
        d_pool = [d for d in [ans - 2, ans - 1, ans + 1, ans + 2, mid] if d > 0 and d != ans]
        opts, ci = shuffle_options(str(ans), [str(x) for x in d_pool[:3]])
        tasks.append({
            "id": f"szyfry-{idx_c:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": "Podążaj za strzałkami. Jaka liczba ukryła się pod obrazkiem?",
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": f"{start} {s1} = {mid}, a następnie {mid} {s2} = {ans}.",
            "verify": {"type": "exact_int", "value": ans}
        })

    return tasks


# =============================================================================
# CATEGORY 4: ciagi-i-rytmy (15 tasks, 7 with SVG beads/patterns)
# =============================================================================

def gen_cat4():
    tasks = []
    cat = "ciagi-i-rytmy"
    label = "Ciągi i rytmy"

    # 1-5: Number sequences with missing term
    seq_specs = [
        ([2, 4, 6, None, 10, 12], 8, "Dodajemy co 2: 2, 4, 6, 8, 10, 12."),
        ([3, 6, 9, 12, None, 18], 15, "Dodajemy co 3: 12 + 3 = 15."),
        ([30, 26, 22, None, 14, 10], 18, "Odejmujemy co 4: 22 − 4 = 18."),
        ([45, 40, 35, None, 25, 20], 30, "Odejmujemy co 5: 35 − 5 = 30."),
        ([39, 36, 33, 30, None, 24], 27, "Odejmujemy co 3: 30 − 3 = 27."),
    ]
    for i, (seq, ans, expl) in enumerate(seq_specs, 1):
        seq_str = ", ".join("★" if x is None else str(x) for x in seq)
        d_pool = [d for d in [ans - 2, ans - 1, ans + 1, ans + 2] if d > 0 and d != ans]
        opts, ci = shuffle_options(str(ans), [str(x) for x in d_pool[:3]])
        tasks.append({
            "id": f"ciagi-{i:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": f"Jaka liczba ukryła się pod gwiazdką w ciągu?\n{seq_str}",
            "svg": None,
            "options": opts,
            "correctIndex": ci,
            "explanation": expl,
            "verify": {"type": "exact_int", "value": ans}
        })

    # 6-10: Color bead rhythms (SVG) — like Zima 2025 zad 17 & Zima 2022 zad 18
    color_defs = {
        "czerwony": ("#EF4444", "#991B1B"),
        "niebieski": ("#3B82F6", "#1E40AF"),
        "zielony": ("#22C55E", "#166534"),
        "żółty": ("#FACC15", "#A16207"),
        "fioletowy": ("#A855F7", "#6B21A8"),
    }
    bead_specs = [
        (["czerwony", "żółty", "niebieski"], 7),               # 7 shown -> idx 7 % 3 = 1 -> żółty
        (["zielony", "czerwony", "żółty", "niebieski"], 6),    # 6 shown -> idx 6 % 4 = 2 -> żółty
        (["niebieski", "fioletowy", "zielony"], 8),            # 8 shown -> idx 8 % 3 = 2 -> zielony
        (["żółty", "czerwony", "czerwony"], 7),                # 7 shown -> idx 7 % 3 = 1 -> czerwony
        (["fioletowy", "niebieski", "żółty", "zielony"], 5),   # 5 shown -> idx 5 % 4 = 1 -> niebieski
    ]
    all_cnames = list(color_defs.keys())
    for idx_b, (motif, shown_len) in enumerate(bead_specs, 6):
        shown = [motif[k % len(motif)] for k in range(shown_len)]
        ans = motif[shown_len % len(motif)]
        # Draw string + beads + "?" circle
        total_slots = shown_len + 1
        spacing = min(38, 300 // total_slots)
        start_x = (360 - (total_slots - 1) * spacing) / 2
        body = f'<line x1="{start_x-16:.1f}" y1="56" x2="{start_x+(total_slots-1)*spacing+16:.1f}" y2="56" stroke="#94A3B8" stroke-width="4" stroke-linecap="round"/>'
        for k, cname in enumerate(shown):
            fill, stroke = color_defs[cname]
            cx = start_x + k * spacing
            body += f'<circle cx="{cx:.1f}" cy="56" r="14" fill="{fill}" stroke="{stroke}" stroke-width="2.2"/>'
        qx = start_x + shown_len * spacing
        body += (
            f'<circle cx="{qx:.1f}" cy="56" r="15" fill="#FFFBEB" stroke="#D97706" stroke-width="2.4" stroke-dasharray="4 3"/>'
            f'<text x="{qx:.1f}" y="62" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="18" fill="#B45309">?</text>'
        )
        svg = svg_wrap(body, 360, 112)
        dists = [c for c in all_cnames if c != ans][:3]
        opts, ci = shuffle_options(ans, dists)
        tasks.append({
            "id": f"ciagi-{idx_b:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": "Koraliki nawleczono według stałej zasady. Jakiego koloru będzie następny koralik?",
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": f"Wzór powtarza się co {len(motif)} koraliki ({', '.join(motif)}), więc następny będzie {ans}.",
            "verify": {"type": "exact_str", "value": ans}
        })

    # 11-12: Picture icon rhythm (SVG) — like Zima 2026 zad 19
    icon_names = {"star": "gwiazdka", "heart": "serduszko", "sun": "słoneczko", "moon": "księżyc", "flower": "kwiatek"}
    pic_specs = [
        (["star", "heart", "sun"], 5),       # 5 shown -> idx 5 % 3 = 2 -> sun
        (["flower", "moon", "star", "heart"], 6),  # 6 shown -> idx 6 % 4 = 2 -> star
    ]
    for idx_p, (motif, shown_len) in enumerate(pic_specs, 11):
        shown = [motif[k % len(motif)] for k in range(shown_len)]
        ans_ic = motif[shown_len % len(motif)]
        ans = icon_names[ans_ic]
        total_slots = shown_len + 1
        spacing = min(46, 310 // total_slots)
        start_x = (360 - (total_slots - 1) * spacing) / 2
        body = ""
        for k, ic in enumerate(shown):
            cx = start_x + k * spacing
            body += f'<circle cx="{cx:.1f}" cy="56" r="19" fill="#FFFFFF" stroke="#64748B" stroke-width="1.8"/>'
            body += icon_svg(ic, cx, 56, size=11)
        qx = start_x + shown_len * spacing
        body += (
            f'<circle cx="{qx:.1f}" cy="56" r="19" fill="#FEF3C7" stroke="#D97706" stroke-width="2.2" stroke-dasharray="4 3"/>'
            f'<text x="{qx:.1f}" y="63" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="20" fill="#B45309">?</text>'
        )
        svg = svg_wrap(body, 360, 112)
        dists = [icon_names[ic] for ic in icon_names if ic != ans_ic][:3]
        opts, ci = shuffle_options(ans, dists)
        tasks.append({
            "id": f"ciagi-{idx_p:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": "Spójrz na ciąg obrazków. Jaki obrazek powinien znaleźć się w pustym kółku?",
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": f"Obrazki powtarzają się cyklicznie, więc kolejne miejsce zajmuje {ans}.",
            "verify": {"type": "exact_str", "value": ans}
        })

    # 13-14: Ordering ascending / descending
    opts13, ci13 = shuffle_options("9, 14, 18, 25", ["14, 9, 18, 25", "9, 18, 14, 25", "25, 18, 14, 9"])
    tasks.append({
        "id": "ciagi-13",
        "category": cat,
        "categoryLabel": label,
        "question": "W którym zestawieniu liczby są uporządkowane rosnąco (od najmniejszej do największej)?",
        "svg": None,
        "options": opts13,
        "correctIndex": ci13,
        "explanation": "9 < 14 < 18 < 25 — każda kolejna liczba jest większa.",
        "verify": {"type": "ascending_list"}
    })

    opts14, ci14 = shuffle_options("32, 27, 19, 11", ["11, 19, 27, 32", "32, 19, 27, 11", "27, 32, 19, 11"])
    tasks.append({
        "id": "ciagi-14",
        "category": cat,
        "categoryLabel": label,
        "question": "W którym zestawieniu liczby są uporządkowane malejąco (od największej do najmniejszej)?",
        "svg": None,
        "options": opts14,
        "correctIndex": ci14,
        "explanation": "32 > 27 > 19 > 11 — każda kolejna liczba jest mniejsza.",
        "verify": {"type": "descending_list"}
    })

    # 15: Odd one out (even vs odd — like Wiosna 2026 zad 7 & Zima 2026 zad 8)
    opts15, ci15 = shuffle_options("17", ["12", "16", "20"])
    tasks.append({
        "id": "ciagi-15",
        "category": cat,
        "categoryLabel": label,
        "question": "Która z liczb NIE pasuje do pozostałych? (Podpowiedź: sprawdź parzystość!)\n12, 16, 17, 20",
        "svg": None,
        "options": opts15,
        "correctIndex": ci15,
        "explanation": "Liczby 12, 16 i 20 są parzyste, a 17 jest nieparzysta.",
        "verify": {"type": "exact_int", "value": 17}
    })

    return tasks


# =============================================================================
# CATEGORY 5: figury-i-przestrzen (15 SVG tasks)
# =============================================================================

def gen_cat5():
    tasks = []
    cat = "figury-i-przestrzen"
    label = "Figury i przestrzeń"

    # 1-5: Count exact geometric shapes on a clear non-overlapping SVG canvas
    shape_tasks = [
        ("kwadratów", "square", 7, 5, 4),    # 7 squares, 5 clear long rectangles, 4 circles
        ("trójkątów", "triangle", 8, 4, 4),  # 8 triangles, 4 squares, 4 circles
        ("kółek", "circle", 9, 5, 4),        # 9 circles, 5 squares, 4 triangles
        ("kwadratów", "square", 6, 6, 3),    # 6 squares, 6 long rectangles, 3 triangles
        ("trójkątów", "triangle", 9, 4, 3),  # 9 triangles, 4 rectangles, 3 circles
    ]
    fills = ["#60A5FA", "#F472B6", "#4ADE80", "#FACC15", "#C084FC", "#FB923C"]
    for i, (target_pl, target_kind, n_target, n_other1, n_other2) in enumerate(shape_tasks, 1):
        if target_kind == "square":
            shapes = ["square"] * n_target + ["rect"] * n_other1 + ["circle"] * n_other2
        elif target_kind == "triangle":
            shapes = ["triangle"] * n_target + ["square"] * n_other1 + ["circle"] * n_other2
        else:
            shapes = ["circle"] * n_target + ["square"] * n_other1 + ["triangle"] * n_other2
        RNG.shuffle(shapes)
        cols = 6
        body = ""
        for idx_s, sh in enumerate(shapes):
            r = idx_s // cols
            c = idx_s % cols
            cx = 36 + c * 57
            cy = 34 + r * 48
            fill = fills[(idx_s + i) % len(fills)]
            if sh == "square":
                body += f'<rect x="{cx-13}" y="{cy-13}" width="26" height="26" fill="{fill}" stroke="#1E293B" stroke-width="2"/>'
            elif sh == "rect":
                # Clearly elongated rectangle (42x16), unmistakably NOT a square
                body += f'<rect x="{cx-21}" y="{cy-8}" width="42" height="16" fill="{fill}" stroke="#1E293B" stroke-width="2"/>'
            elif sh == "circle":
                body += f'<circle cx="{cx}" cy="{cy}" r="13" fill="{fill}" stroke="#1E293B" stroke-width="2"/>'
            elif sh == "triangle":
                body += f'<polygon points="{cx},{cy-14} {cx-15},{cy+12} {cx+15},{cy+12}" fill="{fill}" stroke="#1E293B" stroke-width="2" stroke-linejoin="round"/>'
        rows = math.ceil(len(shapes) / cols)
        h = rows * 48 + 22
        svg = svg_wrap(body, 360, h)
        d_pool = [d for d in [n_target - 2, n_target - 1, n_target + 1, n_target + 2] if d > 0 and d != n_target]
        opts, ci = shuffle_options(str(n_target), [str(x) for x in d_pool[:3]])
        tasks.append({
            "id": f"figury-{i:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": f"Policz dokładnie wszystkie {target_pl[:-2]}y na rysunku. Ile {target_pl} widzisz?" if target_kind != "circle" else "Policz dokładnie wszystkie kółka na rysunku. Ile kółek widzisz?",
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": f"Na rysunku jest dokładnie {n_target} {target_pl}.",
            "verify": {"type": "exact_int", "value": n_target}
        })

    # Fix grammar for square/triangle question wording cleanly:
    tasks[0]["question"] = "Policz wszystkie kwadraty na rysunku. Ile kwadratów widzisz?"
    tasks[1]["question"] = "Policz wszystkie trójkąty na rysunku. Ile trójkątów widzisz?"
    tasks[3]["question"] = "Policz wszystkie kwadraty na rysunku (uważaj na prostokąty!). Ile kwadratów widzisz?"
    tasks[4]["question"] = "Policz wszystkie trójkąty na rysunku. Ile trójkątów widzisz?"

    # 6-10: Grid path arrow coding (signature Fenek task! 4x4 grid with obstacles)
    grid_specs = [
        # (rows, cols, start, goal, walls, start_icon, goal_icon, desc, correct_path, wrong_paths)
        (
            4, 4, (3, 0), (0, 3), [(2, 0), (1, 2)], "bee", "flower",
            "Wskaż drogę, która zaprowadzi pszczółkę do kwiatka (omiń szare kamienie).",
            "→ ↑ ↑ ↑ → →",
            ["↑ ↑ → → → ↑", "→ → ↑ ↑ → ↑", "→ ↑ → ↑ ↑ →"]
        ),
        (
            4, 4, (0, 0), (3, 3), [(0, 2), (2, 1)], "star", "moon",
            "Wskaż drogę, która zaprowadzi gwiazdkę do księżyca (omiń szare pola).",
            "→ ↓ → ↓ ↓ →",
            ["→ → ↓ ↓ ↓ →", "→ ↓ ↓ → → ↓", "↓ ↓ → → → ↓"]
        ),
        (
            4, 4, (3, 3), (0, 0), [(3, 1), (1, 2)], "bee", "apple",
            "Wskaż drogę, która zaprowadzi pszczółkę do jabłka (omiń szare pola).",
            "↑ ↑ ↑ ← ← ←",
            ["← ← ← ↑ ↑ ↑", "↑ ↑ ← ← ↑ ←", "← ↑ ↑ ← ↑ ←"]
        ),
        (
            4, 4, (0, 3), (3, 0), [(1, 3), (2, 1)], "boat", "sun",
            "Wskaż drogę, która zaprowadzi łódkę do słoneczka (omiń szare pola).",
            "← ↓ ↓ ↓ ← ←",
            ["↓ ↓ ← ← ← ↓", "← ← ↓ ↓ ← ↓", "← ← ↓ ↓ ↓ ←"]
        ),
        (
            4, 4, (3, 0), (0, 2), [(2, 1), (1, 0)], "heart", "flower",
            "Wskaż drogę, która zaprowadzi serduszko do kwiatka (omiń szare pola).",
            "→ → ↑ ↑ ↑",
            ["↑ ↑ → → ↑", "→ ↑ ↑ → ↑", "↑ → ↑ ↑ →"]
        ),
    ]

    def sim_path(rows, cols, start, goal, walls, path_str):
        r, c = start
        wall_set = set(walls)
        moves = {"→": (0, 1), "←": (0, -1), "↑": (-1, 0), "↓": (1, 0)}
        for sym in path_str.split():
            dr, dc = moves[sym]
            r += dr
            c += dc
            if not (0 <= r < rows and 0 <= c < cols) or (r, c) in wall_set:
                return False
        return (r, c) == goal

    for idx_g, (rows, cols, start, goal, walls, s_ic, g_ic, q, good, bads) in enumerate(grid_specs, 6):
        assert sim_path(rows, cols, start, goal, walls, good), f"Good path invalid in grid {idx_g}"
        for bp in bads:
            assert not sim_path(rows, cols, start, goal, walls, bp), f"Bad path accidentally valid: {bp} in grid {idx_g}"
        cell = 34
        gx0 = (360 - cols * cell) // 2
        gy0 = 12
        body = ""
        for r in range(rows):
            for c in range(cols):
                x = gx0 + c * cell
                y = gy0 + r * cell
                fill = "#94A3B8" if (r, c) in walls else "#FFFFFF"
                body += f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{fill}" stroke="#334155" stroke-width="2"/>'
                if (r, c) in walls:
                    body += f'<line x1="{x+6}" y1="{y+6}" x2="{x+cell-6}" y2="{y+cell-6}" stroke="#475569" stroke-width="2"/>'
                    body += f'<line x1="{x+cell-6}" y1="{y+6}" x2="{x+6}" y2="{y+cell-6}" stroke="#475569" stroke-width="2"/>'
        body += icon_svg(s_ic, gx0 + start[1] * cell + cell / 2, gy0 + start[0] * cell + cell / 2, size=11)
        body += icon_svg(g_ic, gx0 + goal[1] * cell + cell / 2, gy0 + goal[0] * cell + cell / 2, size=11)
        svg = svg_wrap(body, 360, rows * cell + 24)
        opts, ci = shuffle_options(good, bads)
        tasks.append({
            "id": f"figury-{idx_g:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": q,
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": f"Poprawna droga bez wchodzenia na szare pola to: {good}.",
            "verify": {"type": "grid_path", "rows": rows, "cols": cols, "start": list(start), "goal": list(goal), "walls": [list(w) for w in walls]}
        })

    # 11-15: 3x3 board orientation (like Zima 2024 zad 13 & Zima 2022 zad 13)
    board = [
        ["heart", "flower", "bolt"],
        ["cloud", "sun", "apple"],
        ["boat", "star", "leaf"],
    ]
    pl_ic = {
        "heart": "serduszko", "flower": "kwiatek", "bolt": "błyskawica",
        "cloud": "chmurka", "sun": "słoneczko", "apple": "jabłko",
        "boat": "łódka", "star": "gwiazdka", "leaf": "listek"
    }

    def render_board(b):
        cell = 44
        x0 = (360 - 3 * cell) // 2
        y0 = 10
        out = ""
        for r in range(3):
            for c in range(3):
                x = x0 + c * cell
                y = y0 + r * cell
                out += f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="#FFFFFF" stroke="#334155" stroke-width="2"/>'
                out += icon_svg(b[r][c], x + cell / 2, y + cell / 2, size=13)
        return svg_wrap(out, 360, 3 * cell + 20)

    board_svg = render_board(board)
    board_qs = [
        ("Spójrz na tabelkę. Co znajduje się w prawym górnym rogu?", board[0][2], ["heart", "leaf", "boat"]),
        ("Spójrz na tabelkę. Co znajduje się w lewym dolnym rogu?", board[2][0], ["heart", "leaf", "bolt"]),
        ("Spójrz na tabelkę. Co znajduje się dokładnie na środku?", board[1][1], ["flower", "star", "cloud"]),
        ("Spójrz na tabelkę. Co leży dokładnie pomiędzy łódką a listkiem?", board[2][1], ["sun", "flower", "apple"]),
        ("Spójrz na tabelkę. Co znajduje się tuż nad słoneczkiem?", board[0][1], ["star", "cloud", "apple"]),
    ]
    for idx_q, (q, ans_ic, bad_ics) in enumerate(board_qs, 11):
        ans_pl = pl_ic[ans_ic]
        opts, ci = shuffle_options(ans_pl, [pl_ic[x] for x in bad_ics])
        tasks.append({
            "id": f"figury-{idx_q:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": q,
            "svg": board_svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": f"We wskazanym miejscu tabelki znajduje się {ans_pl}.",
            "verify": {"type": "exact_str", "value": ans_pl}
        })

    return tasks


# =============================================================================
# CATEGORY 6: pieniadze-i-zakupy (15 tasks, 6 with Polish coins SVG)
# =============================================================================

def gen_cat6():
    tasks = []
    cat = "pieniadze-i-zakupy"
    label = "Pieniądze i zakupy"

    # 1-6: Piggybank coins SVG (count coins or find missing money)
    piggy_specs = [
        ([5, 5, 2, 2, 1], None, "Policz wszystkie monety na rysunku. Ile pieniędzy tu leży?"),
        ([5, 2, 2, 2, 1, 1], None, "Ile złotych jest razem na rysunku?"),
        ([5, 5, 5, 2, 1], 25, "Jacek zbiera na klocki za 25 zł. Na rysunku są jego oszczędności. Ile złotych jeszcze mu brakuje?"),
        ([5, 2, 2, 1, 1], 20, "Zosia chce kupić książkę za 20 zł. Tyle ma w skarbonce. Ile pieniędzy jej brakuje?"),
        ([5, 5, 2, 1, 1], 20, "Tomek zbiera na piłkę za 20 zł. Policz monety z rysunku. Ile mu jeszcze brakuje?"),
        ([5, 5, 5, 2, 2, 1], 30, "Maja chce kupić grę za 30 zł. Tyle wysypała ze skarbonki. Ile złotych jej brakuje?"),
    ]
    for i, (coins, price, q) in enumerate(piggy_specs, 1):
        s = sum(coins)
        ans_val = s if price is None else price - s
        spacing = min(56, 300 // len(coins))
        start_x = (360 - (len(coins) - 1) * spacing) / 2
        body = ""
        for k, val in enumerate(coins):
            cx = start_x + k * spacing
            cy = 56 + (8 if k % 2 else -8)
            body += coin_svg(val, cx, cy, r=22)
        svg = svg_wrap(body, 360, 114)
        d_pool = [d for d in [ans_val - 2, ans_val - 1, ans_val + 1, ans_val + 2, ans_val + 3] if d > 0 and d != ans_val]
        opts, ci = shuffle_options(f"{ans_val} zł", [f"{x} zł" for x in d_pool[:3]])
        expl = f"Na rysunku jest razem {s} zł." if price is None else f"W skarbonce jest {s} zł. {price} − {s} = {ans_val} zł."
        tasks.append({
            "id": f"pieniadze-{i:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": q,
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": expl,
            "verify": {"type": "coins_calc", "coins": coins, "price": price}
        })

    # 7-10: Valid Polish coins (1 zł, 2 zł, 5 zł ONLY — no 3 zł, 4 zł, 10 zł coins!)
    coin_sets = [
        (12, "5 zł, 5 zł, 2 zł", ["5 zł, 4 zł, 3 zł", "5 zł, 5 zł, 1 zł", "2 zł, 2 zł, 2 zł, 5 zł"]),
        (9, "5 zł, 2 zł, 2 zł", ["5 zł, 2 zł, 1 zł", "5 zł, 4 zł", "2 zł, 2 zł, 2 zł, 2 zł"]),
        (14, "5 zł, 5 zł, 2 zł, 2 zł", ["5 zł, 5 zł, 4 zł", "5 zł, 5 zł, 2 zł, 1 zł", "2 zł, 2 zł, 5 zł, 2 zł"]),
        (8, "5 zł, 2 zł, 1 zł", ["5 zł, 3 zł", "2 zł, 2 zł, 2 zł, 1 zł", "5 zł, 2 zł, 2 zł"]),
    ]
    for idx_c, (target, good, bads) in enumerate(coin_sets, 7):
        opts, ci = shuffle_options(good, bads)
        tasks.append({
            "id": f"pieniadze-{idx_c:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": f"Jakimi prawdziwymi monetami (1 zł, 2 zł, 5 zł) można zapłacić dokładnie {target} zł?",
            "svg": None,
            "options": opts,
            "correctIndex": ci,
            "explanation": f"Tylko zestaw ({good}) składa się z prawdziwych monet i daje dokładnie {target} zł.",
            "verify": {"type": "valid_coin_set", "target": target}
        })

    # 11-15: Shopping & change word problems
    shop_specs = [
        ("Ala miała 25 zł. Kupiła lody za 7 zł i sok za 5 zł. Ile pieniędzy jej zostało?", 25 - 7 - 5, [11, 14, 12], "Wydała 7 + 5 = 12 zł. Zostało jej 25 − 12 = 13 zł."),
        ("Tata miał 30 zł. Kupił chleb za 6 zł i dwa jogurty po 4 zł każdy. Ile reszty otrzymał?", 30 - 6 - 8, [18, 20, 14], "Wydała 6 + 4 + 4 = 14 zł. Reszta: 30 − 14 = 16 zł."),
        ("Mama kupiła 3 bułki po 2 zł i mleko za 5 zł. Ile zapłaciła razem?", 3 * 2 + 5, [9, 10, 13], "3 bułki to 2 + 2 + 2 = 6 zł. Razem: 6 + 5 = 11 zł."),
        ("W skarbonce są same monety po 2 zł. Razem jest tam 14 zł. Ile monet jest w skarbonce?", 14 // 2, [6, 8, 5], "7 monet po 2 zł daje 14 zł."),
        ("Olek miał 20 zł. Kupił zeszyt za 6 zł, długopis za 4 zł i gumkę za 3 zł. Ile złotych mu zostało?", 20 - 6 - 4 - 3, [6, 8, 9], "Wydała 6 + 4 + 3 = 13 zł. Zostało: 20 − 13 = 7 zł."),
    ]
    for idx_s, (q, ans_v, dist_vs, expl) in enumerate(shop_specs, 11):
        unit = "" if idx_s == 14 else " zł"
        opts, ci = shuffle_options(f"{ans_v}{unit}", [f"{d}{unit}" for d in dist_vs])
        tasks.append({
            "id": f"pieniadze-{idx_s:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": q,
            "svg": None,
            "options": opts,
            "correctIndex": ci,
            "explanation": expl.replace("Wydała", "Wydano"),
            "verify": {"type": "exact_int", "value": ans_v}
        })

    return tasks


# =============================================================================
# CATEGORY 7: czas-i-kalendarz (15 tasks, 6 with analog clock SVG)
# =============================================================================

def clock_svg(hour, minute=0):
    cx, cy, r = 180, 74, 60
    body = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFFFFF" stroke="#1E293B" stroke-width="3.2"/>'
    # Hour ticks and numbers 1..12
    for h in range(1, 13):
        ang = math.radians(h * 30 - 90)
        tx = cx + (r - 14) * math.cos(ang)
        ty = cy + (r - 14) * math.sin(ang) + 5
        x1 = cx + (r - 5) * math.cos(ang)
        y1 = cy + (r - 5) * math.sin(ang)
        x2 = cx + r * math.cos(ang)
        y2 = cy + r * math.sin(ang)
        body += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#475569" stroke-width="2"/>'
        body += f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="800" font-size="13" fill="#0F172A">{h}</text>'
    # Minute hand (longer, blue)
    m_ang = math.radians(minute * 6 - 90)
    mx = cx + (r - 18) * math.cos(m_ang)
    my = cy + (r - 18) * math.sin(m_ang)
    body += f'<line x1="{cx}" y1="{cy}" x2="{mx:.1f}" y2="{my:.1f}" stroke="#2563EB" stroke-width="3.2" stroke-linecap="round"/>'
    # Hour hand (shorter, thick dark navy)
    h_ang = math.radians(((hour % 12) + minute / 60.0) * 30 - 90)
    hx = cx + (r - 30) * math.cos(h_ang)
    hy = cy + (r - 30) * math.sin(h_ang)
    body += f'<line x1="{cx}" y1="{cy}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="#0F172A" stroke-width="5" stroke-linecap="round"/>'
    body += f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="#DC2626"/>'
    return svg_wrap(body, 360, 148)


def gen_cat7():
    tasks = []
    cat = "czas-i-kalendarz"
    label = "Zegar i kalendarz"

    # 1-6: Analog clocks (SVG)
    clock_specs = [
        (3, 0, "3:00", ["12:15", "6:00", "9:00"]),
        (8, 0, "8:00", ["4:00", "12:40", "7:00"]),
        (5, 0, "5:00", ["12:25", "7:00", "6:00"]),
        (10, 0, "10:00", ["2:00", "12:10", "9:00"]),
        (2, 30, "2:30", ["6:10", "3:30", "2:00"]),
        (7, 30, "7:30", ["6:35", "8:30", "7:00"]),
    ]
    for i, (h, m, ans, dists) in enumerate(clock_specs, 1):
        svg = clock_svg(h, m)
        opts, ci = shuffle_options(ans, dists)
        m_desc = "na 12 (pełna godzina)" if m == 0 else "na 6 (wpół do / 30 minut)"
        tasks.append({
            "id": f"czas-{i:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": "Która godzina jest pokazana na zegarze?",
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": f"Krótka wskazówka pokazuje godzinę {h}, a długa jest {m_desc}, więc jest {ans}.",
            "verify": {"type": "exact_str", "value": ans}
        })

    # 7-10: Elapsed hours & minutes
    time_specs = [
        ("Bajka zaczęła się o 15:00 i trwała 2 godziny. O której godzinie się skończyła?", "17:00", ["16:00", "18:00", "13:00"], "15 + 2 = 17, więc bajka skończyła się o 17:00."),
        ("Ile godzin minie od godziny 8:00 do godziny 14:00?", "6 godzin", ["5 godzin", "7 godzin", "8 godzin"], "14 − 8 = 6 godzin."),
        ("Ile minut to 1 godzina i 20 minut?", "80 minut", ["60 minut", "70 minut", "120 minut"], "1 godzina ma 60 minut. 60 + 20 = 80 minut."),
        ("Pół godziny to ile minut?", "30 minut", ["15 minut", "45 minut", "60 minut"], "Godzina ma 60 minut, a połowa z 60 to 30 minut."),
    ]
    for idx_t, (q, ans, dists, expl) in enumerate(time_specs, 7):
        opts, ci = shuffle_options(ans, dists)
        tasks.append({
            "id": f"czas-{idx_t:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": q,
            "svg": None,
            "options": opts,
            "correctIndex": ci,
            "explanation": expl,
            "verify": {"type": "exact_str", "value": ans}
        })

    # 11-15: Days of week & weeks
    days = ["poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota", "niedziela"]
    cal_specs = [
        ("Ile dni mają 2 tygodnie i 4 dni?", "18 dni", ["14 dni", "16 dni", "19 dni"], "2 tygodnie to 14 dni. 14 + 4 = 18 dni."),
        ("Ile dni mają 3 tygodnie i 2 dni?", "23 dni", ["21 dni", "17 dni", "25 dni"], "3 tygodnie to 21 dni. 21 + 2 = 23 dni."),
        ("Jeśli dziś jest środa, to jaki dzień tygodnia będzie za 4 dni?", days[(2 + 4) % 7], ["sobota", "poniedziałek", "piątek"], "Środa → czwartek (1) → piątek (2) → sobota (3) → niedziela (4)."),
        ("Jeśli dziś jest piątek, to jaki dzień tygodnia będzie za 10 dni?", days[(4 + 10) % 7], ["niedziela", "wtorek", "sobota"], "Za 7 dni znowu będzie piątek, a jeszcze 3 dni później — poniedziałek."),
        ("Ile dni mija od poniedziałku do soboty?", "5 dni", ["4 dni", "6 dni", "3 dni"], "Wtorek (1), środa (2), czwartek (3), piątek (4), sobota (5) — razem 5 dni."),
    ]
    for idx_c, (q, ans, dists, expl) in enumerate(cal_specs, 11):
        opts, ci = shuffle_options(ans, dists)
        tasks.append({
            "id": f"czas-{idx_c:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": q,
            "svg": None,
            "options": opts,
            "correctIndex": ci,
            "explanation": expl,
            "verify": {"type": "exact_str", "value": ans}
        })

    return tasks


# =============================================================================
# CATEGORY 8: zadania-z-trescia (15 text tasks: multi-step, basket trap, age, place value)
# =============================================================================

def gen_cat8():
    tasks = []
    cat = "zadania-z-trescia"
    label = "Zadania z treścią"

    specs = [
        # 1-5: Multi-step +/- word problems
        ("Kasia miała 15 naklejek. Oddała koledze 6 naklejek, a potem dostała od taty 4 nowe. Ile naklejek ma teraz Kasia?", "13", ["11", "12", "17"], "15 − 6 = 9, a potem 9 + 4 = 13."),
        ("W autobusie jechało 24 pasażerów. Na przystanku wysiadło 8 osób, a wsiadło 5 osób. Ilu pasażerów jedzie teraz autobusem?", "21", ["19", "20", "27"], "24 − 8 = 16, a 16 + 5 = 21."),
        ("Na półce stało 11 książek. Mama dołożyła 7 książek, a potem Wojtek zabrał 5 książek. Ile książek zostało na półce?", "13", ["12", "14", "15"], "11 + 7 = 18, a 18 − 5 = 13."),
        ("W ogródku zakwitło 22 tulipany. Rano zerwano 7 tulipanów, a po południu zakwitło 6 nowych. Ile tulipanów jest teraz w ogródku?", "21", ["19", "20", "23"], "22 − 7 = 15, a 15 + 6 = 21."),
        ("Tomek kupił 3 paczki po 5 kart. Dwie karty podarował bratu. Ile kart ma teraz Tomek?", "13", ["15", "11", "10"], "3 paczki po 5 to 15 kart. 15 − 2 = 13."),
        # 6-8: Basket trap (fruits vs vegetables!) — classic Fenek!
        ("Zuzia włożyła do koszyka: 5 jabłek, 6 marchewek, 4 gruszki, 3 ogórki i 2 banany. Ile OWOCÓW ma Zuzia w koszyku?", "11", ["20", "14", "9"], "Owoce to tylko jabłka (5), gruszki (4) i banany (2): 5 + 4 + 2 = 11."),
        ("Kamil kupił: 7 pomidorów, 4 śliwki, 5 ziemniaków, 3 gruszki i 4 ogórki. Ile WARZYW kupił Kamil?", "16", ["23", "12", "14"], "Warzywa to pomidory (7), ziemniaki (5) i ogórki (4): 7 + 5 + 4 = 16."),
        ("Ola przyniosła ze sklepu: 6 truskawek, 2 soki, 5 malin, 4 marchewki i 3 borówki. Ile OWOCÓW przyniosła Ola?", "14", ["20", "16", "18"], "Owoce to truskawki (6), maliny (5) i borówki (3): 6 + 5 + 3 = 14."),
        # 9-11: Age & relational comparisons
        ("Antek ma 7 lat. Jego siostra Maja jest o 5 lat starsza. Ile lat ma Maja?", "12 lat", ["11 lat", "13 lat", "2 lata"], "7 + 5 = 12 lat."),
        ("Lena ma 13 lat i jest o 4 lata starsza od swojego brata Kuby. Ile lat ma Kuba?", "9 lat", ["17 lat", "8 lat", "10 lat"], "Kuba jest młodszy, więc 13 − 4 = 9 lat."),
        ("W sadzie rośnie 14 jabłoni oraz o 6 mniej grusz. Ile grusz rośnie w sadzie?", "8", ["20", "9", "7"], "14 − 6 = 8 grusz."),
        # 12-15: Place value & Polish number words (classic Fenek!)
        ("Liczbę 47 można zapisać jako:", "4 dziesiątki i 7 jedności", ["7 dziesiątek i 4 jedności", "40 dziesiątek i 7 jedności", "4 dziesiątki i 17 jedności"], "47 = 40 + 7, czyli 4 dziesiątki i 7 jedności."),
        ("Która liczba składa się z 6 dziesiątek i 3 jedności?", "63", ["36", "603", "66"], "6 dziesiątek to 60, plus 3 jedności = 63."),
        ("Zaznacz zapis cyfrowy liczby: pięćdziesiąt osiem.", "58", ["85", "508", "48"], "Pięćdziesiąt (50) i osiem (8) to 58."),
        ("W pudełku było 20 cukierków. 7 było truskawkowych, a reszta cytrynowych. Ile było cukierków cytrynowych?", "13", ["27", "12", "14"], "20 − 7 = 13 cukierków cytrynowych."),
    ]
    for i, (q, ans, dists, expl) in enumerate(specs, 1):
        opts, ci = shuffle_options(ans, dists)
        tasks.append({
            "id": f"tresc-{i:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": q,
            "svg": None,
            "options": opts,
            "correctIndex": ci,
            "explanation": expl,
            "verify": {"type": "exact_str", "value": ans}
        })

    return tasks


# =============================================================================
# CATEGORY 9: zagadki-logiczne (15 tasks, 5 with SVG shelf / queue)
# =============================================================================

def shelf_svg(rows_colors):
    """Draw 4 labeled shelves (A, B, C, D) with 5 colored balls each."""
    cmap = {
        "R": ("#EF4444", "#991B1B"),
        "B": ("#3B82F6", "#1E40AF"),
        "G": ("#22C55E", "#166534"),
        "Y": ("#FACC15", "#A16207"),
        "P": ("#A855F7", "#6B21A8"),
    }
    body = ""
    coords = [(12, 16), (186, 16), (12, 84), (186, 84)]
    for i, seq in enumerate(rows_colors):
        bx, by = coords[i]
        body += (
            f'<rect x="{bx}" y="{by}" width="162" height="56" rx="10" fill="#FFFFFF" stroke="#64748B" stroke-width="1.8"/>'
            f'<rect x="{bx}" y="{by}" width="24" height="22" rx="6" fill="#1E3A8A"/>'
            f'<text x="{bx+12}" y="{by+15}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="800" font-size="13" fill="#FFFFFF">{chr(65+i)}</text>'
            f'<rect x="{bx+26}" y="{by+42}" width="128" height="6" rx="3" fill="#B45309"/>'
        )
        for k, code in enumerate(seq):
            fill, stroke = cmap[code]
            body += f'<circle cx="{bx+38 + k*26}" cy="{by+30}" r="10.5" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>'
    return svg_wrap(body, 360, 152)


def gen_cat9():
    tasks = []
    cat = "zagadki-logiczne"
    label = "Zagadki logiczne"

    # 1-5: Animal legs (signature Fenek puzzle!)
    leg_specs = [
        ("Kasia zobaczyła na łące konie. Policzyła wszystkie ich nogi — było ich 20. Ile koni zobaczyła Kasia?", "5", ["4", "6", "10"], "Każdy koń ma 4 nogi. 5 × 4 = 20."),
        ("Filip widział w ZOO pingwiny. Policzył ich nogi i było ich 18. Ile pingwinów widział Filip?", "9", ["8", "6", "10"], "Każdy pingwin ma 2 nogi. 9 × 2 = 18."),
        ("Na podwórku są 2 kotki i 4 kury. Ile nóg mają razem wszystkie te zwierzęta?", "16", ["12", "14", "18"], "2 kotki to 2×4 = 8 nóg, a 4 kury to 4×2 = 8 nóg. Razem: 8 + 8 = 16."),
        ("Na łące bawiły się 4 pieski i 3 kaczki. Jeden piesek pobiegł do domu. Ile nóg mają razem zwierzęta, które zostały?", "18", ["22", "14", "16"], "Zostały 3 pieski (3×4 = 12 nóg) i 3 kaczki (3×2 = 6 nóg). 12 + 6 = 18."),
        ("W zagrodzie są tylko kury i króliki. Razem jest 6 zwierząt i mają łącznie 16 nóg. Ile jest królików?", "2", ["3", "4", "1"], "2 króliki (8 nóg) + 4 kury (8 nóg) = 6 zwierząt i 16 nóg."),
    ]
    for i, (q, ans, dists, expl) in enumerate(leg_specs, 1):
        opts, ci = shuffle_options(ans, dists)
        tasks.append({
            "id": f"logika-{i:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": q,
            "svg": None,
            "options": opts,
            "correctIndex": ci,
            "explanation": expl,
            "verify": {"type": "exact_int", "value": int(ans)}
        })

    # 6-8: Shelves with colored balls (SVG — signature Fenek logic!)
    shelves = [
        (
            "Żółta kulka leży na środku. Czerwona jest pierwsza od lewej, a niebieska ostatnia od prawej. Która to półka?",
            ["RGYPB", "RYGPB", "BGYPR", "RGPBY"],
            0,
            "Na półce A: 1. czerwona, 3. (środek) żółta, 5. niebieska."
        ),
        (
            "Zielona kulka leży na środku. Fioletowa leży tuż po jej lewej stronie, a czerwona jest na samym prawym końcu. Która to półka?",
            ["BGPPR", "BPGYR", "RYGPB", "YPG RB".replace(" ", "")],
            1,
            "Na półce B (niebieska, fioletowa, zielona, żółta, czerwona) spełnione są wszystkie warunki."
        ),
        (
            "Niebieska kulka leży na środku, żółta pierwsza z lewej, a zielona nie leży obok żółtej. Która to półka?",
            ["YGBPR", "YRBGP", "RYBGP", "YGRBP"],
            1,
            "Na półce B (żółta, czerwona, niebieska, zielona, fioletowa) żółta jest pierwsza, niebieska na środku, a zielona nie dotyka żółtej."
        ),
    ]
    # Double-check shelf 7 distractor 3 wasn't equal to good
    shelves[1] = (
        "Zielona kulka leży na środku. Fioletowa leży tuż po jej lewej stronie, a czerwona jest na samym prawym końcu. Która to półka?",
        ["BGPYR", "BPGYR", "RGYPB", "YGPBR"],
        1,
        "Na półce B: środek to zielona, po jej lewej fioletowa, a na prawym końcu czerwona."
    )
    shelf_labels = ["Półka A", "Półka B", "Półka C", "Półka D"]
    for idx_sh, (q, rows_c, win_idx, expl) in enumerate(shelves, 6):
        svg = shelf_svg(rows_c)
        ans = shelf_labels[win_idx]
        dists = [l for j, l in enumerate(shelf_labels) if j != win_idx]
        opts, ci = shuffle_options(ans, dists)
        tasks.append({
            "id": f"logika-{idx_sh:02d}",
            "category": cat,
            "categoryLabel": label,
            "question": q,
            "svg": svg,
            "options": opts,
            "correctIndex": ci,
            "explanation": expl,
            "verify": {"type": "exact_str", "value": ans}
        })

    # 9-10: Queue / train wagons with SVG!
    # 9: 7 wagons numbered visually 1..7 from left (locomotive on left)
    def train_svg(n_wagons, highlight_idx=None):
        body = ""
        # Locomotive nose on left
        body += '<rect x="14" y="42" width="32" height="32" rx="6" fill="#EF4444" stroke="#991B1B" stroke-width="2"/>'
        body += '<rect x="20" y="28" width="10" height="14" rx="2" fill="#334155"/>'
        body += '<circle cx="24" cy="78" r="6" fill="#1E293B"/><circle cx="38" cy="78" r="6" fill="#1E293B"/>'
        w = 36
        gap = 8
        for k in range(n_wagons):
            x = 54 + k * (w + gap)
            fill = "#FEF08A" if highlight_idx == k else "#DBEAFE"
            body += f'<line x1="{x-gap}" y1="62" x2="{x}" y2="62" stroke="#475569" stroke-width="3"/>'
            body += f'<rect x="{x}" y="44" width="{w}" height="30" rx="5" fill="{fill}" stroke="#1E40AF" stroke-width="2"/>'
            body += f'<circle cx="{x+9}" cy="78" r="5" fill="#1E293B"/><circle cx="{x+w-9}" cy="78" r="5" fill="#1E293B"/>'
            if highlight_idx == k:
                body += icon_svg("star", x + w / 2, 59, size=10)
        return svg_wrap(body, 360, 102)

    opts9, ci9 = shuffle_options("5. wagonik od początku", ["4. wagonik od początku", "6. wagonik od początku", "2. wagonik od początku"])
    tasks.append({
        "id": "logika-09",
        "category": cat,
        "categoryLabel": label,
        "question": "Za lokomotywą jedzie 7 wagoników. Gwiazdka jedzie w 3. wagoniku od końca. Który to wagonik, licząc od początku?",
        "svg": train_svg(7, 4),
        "options": opts9,
        "correctIndex": ci9,
        "explanation": "Wagoniki od końca to: 7 (1.), 6 (2.), 5 (3.). Gwiazdka jest w 5. wagoniku od początku.",
        "verify": {"type": "exact_str", "value": "5. wagonik od początku"}
    })

    opts10, ci10 = shuffle_options("7 osób", ["8 osób", "6 osób", "9 osób"])
    tasks.append({
        "id": "logika-10",
        "category": cat,
        "categoryLabel": label,
        "question": "W kolejce po lody przed Olem stoją 3 osoby, a za Olem stoją 3 osoby. Ile wszystkich osób stoi w tej kolejce?",
        "svg": None,
        "options": opts10,
        "correctIndex": ci10,
        "explanation": "3 osoby przed Olem + sam Olo (1) + 3 osoby za Olem = 7 osób.",
        "verify": {"type": "exact_str", "value": "7 osób"}
    })

    # 11-15: Reverse operations, frog jumps, equal stacks, balance scale SVG!
    opts11, ci11 = shuffle_options("10", ["9", "11", "16"])
    tasks.append({
        "id": "logika-11",
        "category": cat,
        "categoryLabel": label,
        "question": "Mam na myśli pewną liczbę. Najpierw dodałam do niej 6, a potem odjęłam 3. Otrzymałam 13. Jaką liczbę mam na myśli?",
        "svg": None,
        "options": opts11,
        "correctIndex": ci11,
        "explanation": "Liczymy od końca: 13 + 3 = 16, a 16 − 6 = 10. (Sprawdzenie: 10 + 6 − 3 = 13).",
        "verify": {"type": "exact_int", "value": 10}
    })

    opts12, ci12 = shuffle_options("12 skoków", ["9 skoków", "8 skoków", "16 skoków"])
    tasks.append({
        "id": "logika-12",
        "category": cat,
        "categoryLabel": label,
        "question": "Żabka wykonuje 4 skoki w ciągu 2 minut. Ile skoków wykona w ciągu 6 minut?",
        "svg": None,
        "options": opts12,
        "correctIndex": ci12,
        "explanation": "W 6 minutach mieszczą się trzy odcinki po 2 minuty: 4 + 4 + 4 = 12 skoków.",
        "verify": {"type": "exact_str", "value": "12 skoków"}
    })

    opts13, ci13 = shuffle_options("9", ["8", "7", "10"])
    tasks.append({
        "id": "logika-13",
        "category": cat,
        "categoryLabel": label,
        "question": "Bartek ma 18 klocków i chce ułożyć dwie równe wieże. Ile klocków będzie w każdej wieży?",
        "svg": None,
        "options": opts13,
        "correctIndex": ci13,
        "explanation": "Połowa z 18 to 9 (9 + 9 = 18).",
        "verify": {"type": "exact_int", "value": 9}
    })

    # 14: Balance scale SVG! Left pan: two identical crates, Right pan: 12 kg -> one crate = 6 kg!
    scale_body = (
        # Base & beam (level)
        '<polygon points="180,90 162,126 198,126" fill="#64748B" stroke="#1E293B" stroke-width="2"/>'
        '<line x1="76" y1="88" x2="284" y2="88" stroke="#1E293B" stroke-width="5" stroke-linecap="round"/>'
        # Left pan
        '<path d="M 44 88 L 128 88 L 118 100 L 54 100 Z" fill="#CBD5E1" stroke="#334155" stroke-width="2"/>'
        + icon_svg("square", 66, 70, size=15)
        + icon_svg("square", 104, 70, size=15)
        # Right pan
        + '<path d="M 232 88 L 316 88 L 306 100 L 242 100 Z" fill="#CBD5E1" stroke="#334155" stroke-width="2"/>'
        + '<rect x="252" y="50" width="44" height="36" rx="6" fill="#334155" stroke="#0F172A" stroke-width="2"/>'
        + '<text x="274" y="74" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="16" fill="#FFFFFF">12 kg</text>'
    )
    svg14 = svg_wrap(scale_body, 360, 138)
    opts14, ci14 = shuffle_options("6 kg", ["4 kg", "5 kg", "10 kg"])
    tasks.append({
        "id": "logika-14",
        "category": cat,
        "categoryLabel": label,
        "question": "Waga jest w równowadze. Dwie jednakowe skrzynki ważą tyle co odważnik 12 kg. Ile waży jedna skrzynka?",
        "svg": svg14,
        "options": opts14,
        "correctIndex": ci14,
        "explanation": "6 kg + 6 kg = 12 kg, więc jedna skrzynka waży 6 kg.",
        "verify": {"type": "exact_str", "value": "6 kg"}
    })

    # 15: Sum + difference puzzle (like Wiosna 2026 zad 22)
    opts15, ci15 = shuffle_options("10", ["8", "9", "12"])
    tasks.append({
        "id": "logika-15",
        "category": cat,
        "categoryLabel": label,
        "question": "W pudełku jest 16 klocków czerwonych i niebieskich. Czerwonych jest o 4 więcej niż niebieskich. Ile jest klocków czerwonych?",
        "svg": None,
        "options": opts15,
        "correctIndex": ci15,
        "explanation": "10 czerwonych + 6 niebieskich = 16 klocków, a 10 − 6 = 4.",
        "verify": {"type": "exact_int", "value": 10}
    })

    return tasks


def main():
    all_tasks = (
        gen_cat1()
        + gen_cat2()
        + gen_cat3()
        + gen_cat4()
        + gen_cat5()
        + gen_cat6()
        + gen_cat7()
        + gen_cat8()
        + gen_cat9()
    )
    os.makedirs("/home/antigravity/src/data", exist_ok=True)
    out_path = "/home/antigravity/src/data/tasks.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_tasks, f, ensure_ascii=False, indent=2)
    print(f"Generated {len(all_tasks)} tasks -> {out_path}")
    by_cat = {}
    svg_cnt = 0
    for t in all_tasks:
        by_cat[t["category"]] = by_cat.get(t["category"], 0) + 1
        if t.get("svg"):
            svg_cnt += 1
    for k, v in by_cat.items():
        print(f"  {k}: {v}")
    print(f"Total with inline SVG: {svg_cnt}/{len(all_tasks)}")


if __name__ == "__main__":
    main()
