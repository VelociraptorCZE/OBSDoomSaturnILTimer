# SPDX-FileCopyrightText: 2026 Šimon Raichl
# SPDX-License-Identifier: MIT

import time
import threading

from constants.timer import IDLE_TEXT
from utils.format_time import format_time

class TimerState:
    def __init__(self):
        self.lock = threading.Lock()
        self.running = False
        self.start_time = None
        self.display_text = IDLE_TEXT
        self.black_streak = 0
        self.quit_requested = False

    def get_display_text(self) -> str:
        with self.lock:
            if self.running and self.start_time is not None:
                return format_time(time.perf_counter() - self.start_time)

            return self.display_text