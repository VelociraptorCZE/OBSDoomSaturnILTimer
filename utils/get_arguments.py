# SPDX-FileCopyrightText: 2026 Šimon Raichl
# SPDX-License-Identifier: MIT

import argparse
from pynput import keyboard

from constants.default_keybinds import RESET_KEY, START_KEY

CTRL_KEYS = { keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r }

def parse_key(value: str):
    key = getattr(keyboard.Key, value.lower(), None)
    if key is not None:
        return key
    if len(value) == 1:
        return keyboard.KeyCode.from_char(value)
    raise argparse.ArgumentTypeError(
        "Key name or one character expected"
    )

# pynput differs between ctrl_l and ctrl_r, but we want to unify both ctrl keys
def normalize_key(key):
    if key in CTRL_KEYS:
        return keyboard.Key.ctrl

    return key


def is_pressed_key(pressed_key, configured_key) -> bool:
    pressed_key = normalize_key(pressed_key)
    configured_key = normalize_key(configured_key)

    if isinstance(pressed_key, keyboard.KeyCode) and isinstance(configured_key, keyboard.KeyCode):
        return (
            pressed_key.char is not None
            and configured_key.char is not None
            and (pressed_key.char.casefold() == configured_key.char.casefold())
        )

    return pressed_key == configured_key


def get_arguments():
    parser = argparse.ArgumentParser(description="DOOM Saturn OBS IL Timer")
    parser.add_argument(
        "--resetKey",
        type=parse_key,
        default=RESET_KEY,
        help=f"Key name or single character (default: {RESET_KEY.name})",
    )
    parser.add_argument(
        "--startKey",
        type=parse_key,
        default=START_KEY,
        help=f"Key name or single character (default: {START_KEY.name})",
    )

    return parser.parse_args()