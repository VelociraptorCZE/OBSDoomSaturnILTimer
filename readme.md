# DOOM Saturn OBS IL Timer

This timer is used for approximate timing in IL runs in Doom on Saturn. It will be very close to the actual time, however it isn't 100% accurate. It was designed to be a support tool for immediate time feedback of your run.

## Timing

- **Automatic:** The timer starts when the HUD is detected and stops when the center of the screen turns black. Automatic detection is reliable only in windowed mode.
- **Manual:** Press **F9** to start and **Enter** to reset/stop. Press **Esc** to quit. Manual controls are useful when playing fullscreen. You can also specify your own start and stop keys.

## Run

```powershell
py obs_doom_saturn_il_timer.py --resetKey enter --startKey r
```

Or with default setting without any parameters.

```powershell
python obs_doom_saturn_il_timer.py
```

If you want to have this time on a video, then don't forget to add this URL to your OBS Browser Source! Port isn't configurable right now.

```text
http://127.0.0.1:5470/
```