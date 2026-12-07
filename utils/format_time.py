# SPDX-FileCopyrightText: 2026 Šimon Raichl
# SPDX-License-Identifier: MIT

def format_time(seconds: float) -> str:
    total_ms = round(max(0.0, seconds) * 1000)
    total_sec, ms = divmod(total_ms, 1000)
    mins, secs = divmod(total_sec, 60)

    return f"{mins:02d}:{secs:02d}.{ms:03d}"
