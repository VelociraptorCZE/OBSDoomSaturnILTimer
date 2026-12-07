# SPDX-FileCopyrightText: 2026 Šimon Raichl
# SPDX-License-Identifier: MIT

import numpy

from constants.timer import BLACK_THRESHOLD, SAMPLE_STEP

# Screenshot is cropped to work with an emulator running in the windowed mode
# 640x640 was used just for rough estimate 
# and it's enough to make a clear distinction between level and intermission screens.

def is_full_black_screen(frame_pixels: numpy.ndarray) -> bool:
    full_sample = frame_pixels[::SAMPLE_STEP, ::SAMPLE_STEP, :3]

    if numpy.max(full_sample) <= BLACK_THRESHOLD:
        return True

    height, width = frame_pixels.shape[:2]
    crop_height = min(640, height)
    crop_width = min(640, width)
    top = (height - crop_height) // 2
    left = (width - crop_width) // 2

    center = frame_pixels[
        top:top + crop_height,
        left:left + crop_width,
        :3,
    ]

    sample = center[::SAMPLE_STEP, ::SAMPLE_STEP, :]

    return bool(numpy.max(sample) <= BLACK_THRESHOLD)