# SPDX-FileCopyrightText: 2026 Šimon Raichl
# SPDX-License-Identifier: MIT

from pathlib import Path

import cv2
import numpy

_TEMPLATE_PATH = (
    Path(__file__).resolve().parent.parent / "img" / "hud_template.png"
)
_TEMPLATE = cv2.imread(str(_TEMPLATE_PATH), cv2.IMREAD_GRAYSCALE)

if _TEMPLATE is None:
    raise FileNotFoundError(f"HUD template not found: {_TEMPLATE_PATH}")


def is_hud_visible(frame_pixels: numpy.ndarray) -> bool:
    screen = cv2.cvtColor(frame_pixels, cv2.COLOR_BGRA2GRAY)
    template_height, template_width = _TEMPLATE.shape
    if screen.shape[0] < template_height or screen.shape[1] < template_width:
        return False

    matches = cv2.matchTemplate(screen, _TEMPLATE, cv2.TM_CCOEFF_NORMED)
    _, best_match, _, _ = cv2.minMaxLoc(matches)
    return best_match >= 0.90