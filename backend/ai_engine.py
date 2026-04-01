"""
OnchoScan AI Engine — Breast Cancer Detection
=============================================
Mock pipeline that simulates a real model output.
To swap in your real model:
  1. Replace `_run_model(image_path)` with your inference call.
  2. Return the same dict format.
  3. Everything else (zones, risk, report) works automatically.
"""

import random
import math
import json
from PIL import Image


# ── Zone templates for mammography ──────────────────────────
ZONE_TEMPLATES = {
    'high': [
        {'label': 'Primary Lesion', 'type': 'Spiculated mass — adenocarcinoma pattern', 'color': '#ef4444'},
        {'label': 'Microcalcification Cluster', 'type': 'Suspicious calcifications — BIRADS 5', 'color': '#ef4444'},
    ],
    'suspicious': [
        {'label': 'Irregular Density', 'type': 'Asymmetric density — requires biopsy', 'color': '#f59e0b'},
        {'label': 'Lymph Node', 'type': 'Enlarged axillary node involvement', 'color': '#f59e0b'},
    ],
    'roi': [
        {'label': 'Region of Interest', 'type': 'Architectural distortion — monitor', 'color': '#3b82f6'},
        {'label': 'Dense Tissue', 'type': 'Heterogeneous dense tissue — BIRADS C', 'color': '#3b82f6'},
    ],
    'normal': [
        {'label': 'Normal Tissue', 'type': 'Fibroglandular tissue — benign', 'color': '#10b981'},
    ]
}


def _run_model(image_path: str) -> dict:
    """
    ─────────────────────────────────────────────────────────
    MOCK MODEL — Replace this function with your real model.
    ─────────────────────────────────────────────────────────
    Expected return:
    {
        'malignancy_score': float (0.0–1.0),
        'raw_zones': [
            {
                'x': float (0–1, relative),
                'y': float (0–1, relative),
                'r': float (0–1, relative radius),
                'confidence': float (0–1),
                'category': 'high'|'suspicious'|'roi'|'normal'
            },
            ...
        ]
    }
    """
    try:
        img = Image.open(image_path)
        w, h = img.size
        # Use image pixel stats to vary the mock output
        img_gray = img.convert('L')
        pixels = list(img_gray.getdata())
        mean_brightness = sum(pixels) / len(pixels) if pixels else 128
        variance = sum((p - mean_brightness) ** 2 for p in pixels[:5000]) / 5000
        seed_val = int(mean_brightness * 100 + variance) % 1000
    except Exception:
        seed_val = random.randint(0, 999)

    rng = random.Random(seed_val)

    # Simulate malignancy score based on image characteristics
    malignancy = round(rng.uniform(0.55, 0.97), 3)

    # Generate 2-4 detection zones
    n_zones = rng.randint(2, 4)
    zones = []
    placed = []

    def no_overlap(x, y, r):
        for px, py, pr in placed:
            if math.sqrt((x-px)**2 + (y-py)**2) < (r + pr + 0.05):
                return False
        return True

    zone_categories = ['high'] + rng.choices(['suspicious', 'roi', 'normal'], k=n_zones - 1)
    rng.shuffle(zone_categories)

    for cat in zone_categories:
        for _ in range(20):
            x = rng.uniform(0.15, 0.85)
            y = rng.uniform(0.15, 0.85)
            r = rng.uniform(0.04, 0.10)
            if no_overlap(x, y, r):
                placed.append((x, y, r))
                conf_range = {
                    'high': (0.82, 0.97),
                    'suspicious': (0.65, 0.84),
                    'roi': (0.50, 0.72),
                    'normal': (0.88, 0.99)
                }[cat]
                zones.append({
                    'x': round(x, 4),
                    'y': round(y, 4),
                    'r': round(r, 4),
                    'confidence': round(rng.uniform(*conf_range), 3),
                    'category': cat
                })
                break

    return {
        'malignancy_score': malignancy,
        'raw_zones': zones
    }


def analyze(image_path: str) -> dict:
    """Full pipeline: run model → enrich zones → compute risk → return result dict."""
    raw = _run_model(image_path)
    score = raw['malignancy_score']

    # Risk level
    if score >= 0.80:
        risk_level = 'High'
        stage = 'II-A' if score < 0.90 else 'II-B'
    elif score >= 0.55:
        risk_level = 'Moderate'
        stage = 'I-B'
    else:
        risk_level = 'Low'
        stage = 'I-A'

    # Enrich zones with labels
    enriched_zones = []
    used = {cat: 0 for cat in ZONE_TEMPLATES}
    for i, z in enumerate(raw['raw_zones']):
        cat = z['category']
        templates = ZONE_TEMPLATES[cat]
        idx = used[cat] % len(templates)
        tmpl = templates[idx]
        used[cat] += 1
        enriched_zones.append({
            'id': i + 1,
            'label': tmpl['label'],
            'type': tmpl['type'],
            'color': tmpl['color'],
            'category': cat,
            'confidence': z['confidence'],
            'x': z['x'],
            'y': z['y'],
            'r': z['r'],
        })

    # Largest lesion estimate (based on relative radius × assumed 18cm FOV)
    if enriched_zones:
        max_r = max(z['r'] for z in enriched_zones)
        largest_cm = round(max_r * 18, 1)
    else:
        largest_cm = 0.0

    return {
        'malignancy_score': round(score * 100, 1),
        'risk_level': risk_level,
        'stage': stage,
        'zones': enriched_zones,
        'zone_count': len(enriched_zones),
        'largest_lesion_cm': largest_cm,
        'confidence_seg': round(random.uniform(0.91, 0.98), 3),
        'confidence_cls': round(random.uniform(0.88, 0.97), 3),
        'confidence_loc': round(random.uniform(0.85, 0.95), 3),
        'birads': _birads(score),
        'recommendation': _recommendation(score),
    }


def _birads(score: float) -> str:
    if score >= 0.90: return 'BIRADS 5 — Highly suggestive of malignancy'
    if score >= 0.75: return 'BIRADS 4C — High suspicion'
    if score >= 0.60: return 'BIRADS 4B — Moderate suspicion'
    if score >= 0.45: return 'BIRADS 4A — Low suspicion'
    return 'BIRADS 3 — Probably benign'


def _recommendation(score: float) -> str:
    if score >= 0.80:
        return 'Immediate biopsy and oncology referral recommended.'
    if score >= 0.55:
        return 'Core needle biopsy advised within 2 weeks. Follow-up imaging in 3 months.'
    return 'Short-interval follow-up mammography in 6 months. Clinical correlation advised.'