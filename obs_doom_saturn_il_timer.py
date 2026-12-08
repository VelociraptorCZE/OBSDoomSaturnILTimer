# SPDX-FileCopyrightText: 2026 Šimon Raichl
# SPDX-License-Identifier: MIT

import threading
import time
import mss
import numpy

from http.server import ThreadingHTTPServer
from functools import partial
from pynput import keyboard
from models.TimerHandler import TimerHandler
from models.TimerState import TimerState
from utils.is_hud_visible import is_hud_visible
from utils.format_time import format_time
from utils.get_arguments import get_arguments, is_pressed_key
from utils.is_full_black_screen import is_full_black_screen
from constants.timer import CONSECUTIVE_BLACK_FRAMES, IDLE_TEXT
from constants.default_keybinds import QUIT_KEY

HOST = "127.0.0.1"
PORT = 5470
HUD_POLL_INTERVAL = 0.05

def main() -> None:
    state = TimerState()
    server = ThreadingHTTPServer((HOST, PORT), partial(TimerHandler, state))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    arguments = get_arguments()

    def on_press(key):
        with state.lock:
            if key == QUIT_KEY:
                state.is_quit_requested = True
                return False

            if is_pressed_key(key, arguments.resetKey):
                if state.start_time is not None:
                    print("Segment reset", flush=True)

                state.is_running = False
                state.start_time = None
                state.black_frames_streak = 0
                state.display_text = IDLE_TEXT

            elif is_pressed_key(key, arguments.startKey) and not state.is_running:
                print("Segment started", flush=True)
                state.start_time = time.perf_counter()
                state.black_frames_streak = 0
                state.is_running = True

    listener = keyboard.Listener(on_press=on_press)
    listener.start()

    print(f"==== DOOM Saturn OBS IL Timer ====")
    print(f"\n\nControls:\n\nSTART: {arguments.startKey}\nRESET: {arguments.resetKey}\nQUIT: {QUIT_KEY}")
    print("====================================")
    print(f"Paste this URL into your browser input in OBS: http://{HOST}:{PORT}/")
    print("\n\n== Logs: ==\n")

    with mss.MSS() as sct:
        monitor = sct.monitors[1]

        while True:
            with state.lock:
                if state.is_quit_requested:
                    break
                is_running = state.is_running
                start_time = state.start_time

            if not is_running:
                frame_pixels = numpy.array(sct.grab(monitor), dtype=numpy.uint8)

                if is_hud_visible(frame_pixels):
                    with state.lock:
                        if not state.is_running and not state.is_quit_requested:
                            print("Segment started", flush=True)
                            state.start_time = time.perf_counter()
                            state.black_frames_streak = 0
                            state.is_running = True
                else:
                    time.sleep(HUD_POLL_INTERVAL)

                continue

            frame_pixels = numpy.array(sct.grab(monitor), dtype=numpy.uint8)
            now = time.perf_counter()
            black = is_full_black_screen(frame_pixels)

            with state.lock:
                if not state.is_running:
                    continue
                if black:
                    state.black_frames_streak += 1
                    if state.black_frames_streak >= CONSECUTIVE_BLACK_FRAMES:
                        final_time = format_time(now - start_time)
                        state.is_running = False
                        state.display_text = final_time
                        print(f"Segment finished in: {final_time}", flush=True)
                else:
                    state.black_frames_streak = 0

    listener.stop()
    server.shutdown()
    server.server_close()

if __name__ == "__main__":
    main()
