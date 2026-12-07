# SPDX-FileCopyrightText: 2026 Šimon Raichl
# SPDX-License-Identifier: MIT

from pathlib import Path

import cv2
import numpy

TEMPLATE_PATH = (
    Path(__file__).resolve().parent.parent / "img" / "hud_template.png"
)

TEMPLATE = cv2.imread(str(TEMPLATE_PATH), cv2.IMREAD_GRAYSCALE)

if TEMPLATE is None:
    raise FileNotFoundError(f"HUD template not found: {TEMPLATE_PATH}")

MATCH_THRESHOLD = 0.85

def is_hud_visible(frame_pixels: numpy.ndarray) -> bool:
    screen = cv2.cvtColor(frame_pixels, cv2.COLOR_BGRA2GRAY)
    template_height, template_width = TEMPLATE.shape

    if screen.shape[0] >= template_height and screen.shape[1] >= template_width:
        matches = cv2.matchTemplate(screen, TEMPLATE, cv2.TM_CCOEFF_NORMED)
        _, best_match, _, _ = cv2.minMaxLoc(matches)

        if best_match >= MATCH_THRESHOLD:
            return True

    half_screen = cv2.resize(
        screen, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA
    )

    max_scale = min(
        half_screen.shape[1] / template_width,
        half_screen.shape[0] / template_height,
    )

    if max_scale < 0.1:
        return False

    coarse_scales = [
        scale / 100
        for scale in range(10, int(max_scale * 100) + 1, 25)
    ]

    coarse_scales.append(max_scale)
    coarse_scales = sorted(set(coarse_scales))
    best_scale = None
    best_match = 0.0

    def match_at_scale(scale: float) -> float:
        scaled_width = max(1, int(round(template_width * scale)))
        scaled_height = max(1, int(round(template_height * scale)))
        interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_NEAREST
        scaled_template = cv2.resize(
            TEMPLATE,
            (scaled_width, scaled_height),
            interpolation=interpolation,
        )

        matches = cv2.matchTemplate(
            half_screen, scaled_template, cv2.TM_CCOEFF_NORMED
        )

        return float(cv2.minMaxLoc(matches)[1])

    for scale in coarse_scales:
        score = match_at_scale(scale)

        if score >= MATCH_THRESHOLD:
            return True

        if score > best_match:
            best_match = score
            best_scale = scale

    if best_scale is None or best_match < 0.30:
        return False

    first_scale = max(0.1, best_scale - 0.25)
    last_scale = min(max_scale, best_scale + 0.25)
    first_percent = int(round(first_scale * 100))
    last_percent = int(round(last_scale * 100))

    for scale_percent in range(first_percent, last_percent + 1, 5):
        scale = scale_percent / 100

        if scale in coarse_scales:
            continue

        if match_at_scale(scale) >= MATCH_THRESHOLD:
            return True

    return False