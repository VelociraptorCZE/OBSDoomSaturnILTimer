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

MATCH_THRESHOLD = 0.6
MIN_SCALE = 0.25
STRETCH_FACTORS = (1.1, 1.25)

def is_hud_visible(frame_pixels: numpy.ndarray) -> bool:
    screen = cv2.cvtColor(frame_pixels, cv2.COLOR_BGRA2GRAY)
    height, width = screen.shape
    screen = screen[int(height * 0.55):, int(width * 0.1):int(width * 0.9)]
    resize_factor = 0.25 if width >= 1280 else 0.5
    half_screen = cv2.resize(
        screen,
        None,
        fx=resize_factor,
        fy=resize_factor,
        interpolation=cv2.INTER_AREA,
    )
    template_height, template_width = TEMPLATE.shape

    best_scale = 0.0
    best_stretch = 1.0
    best_match = 0.0

    def match_at_scale(scale: float, stretch: float) -> float:
        scaled_width = max(1, int(round(template_width * scale * stretch)))
        scaled_height = max(1, int(round(template_height * scale)))

        if (
            scaled_width > half_screen.shape[1]
            or scaled_height > half_screen.shape[0]
        ):
            return 0.0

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

    for stretch in STRETCH_FACTORS:
        max_scale = min(
            half_screen.shape[1] / (template_width * stretch),
            half_screen.shape[0] / template_height,
        )

        if max_scale < MIN_SCALE:
            continue

        scale_percents = list(
            range(int(MIN_SCALE * 100), int(max_scale * 100) + 1, 25)
        )
        scale_percents.append(int(round(max_scale * 100)))

        for scale_percent in sorted(set(scale_percents)):
            scale = scale_percent / 100
            score = match_at_scale(scale, stretch)

            if score >= MATCH_THRESHOLD:
                return True

            if score > best_match:
                best_match = score
                best_scale = scale
                best_stretch = stretch

    if best_match < 0.30:
        return False

    for stretch_percent in range(
        max(70, int(round(best_stretch * 100)) - 10),
        min(140, int(round(best_stretch * 100)) + 10) + 1,
        5,
    ):
        stretch = stretch_percent / 100
        max_scale = min(
            half_screen.shape[1] / (template_width * stretch),
            half_screen.shape[0] / template_height,
        )
        if max_scale < MIN_SCALE:
            continue

        first_scale = max(MIN_SCALE, best_scale - 0.25)
        last_scale = min(max_scale, best_scale + 0.25)

        for scale_percent in range(
            int(round(first_scale * 100)),
            int(round(last_scale * 100)) + 1,
            1,
        ):
            if match_at_scale(scale_percent / 100, stretch) >= MATCH_THRESHOLD:
                return True

    return False
