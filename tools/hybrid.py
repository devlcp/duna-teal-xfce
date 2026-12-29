"""Render Hybrid GTK and Xfwm controls for the shared theme packager."""
import subprocess

# Light hover, Dark hover, Light press, Dark press
FACES = {
    "default": ("#32616b", "#a6d1da", "#214852", "#86b9c5"),
    "minimize": ("#805008", "#dfb967", "#653c06", "#caa04a"),
    "maximize": ("#286046", "#95bba6", "#194a35", "#79aa8d"),
    "close": ("#aa4934", "#ee9d82", "#873522", "#dd8065"),
}
STATES = {"": "active", "-backdrop": "inactive", "-hover": "prelight", "-active": "pressed"}
PATHS = {
    "menu": "M2.8 5.4C5.8 2.5 8.2 7.5 11.2 4.6M2.8 9.4C5.8 6.5 8.2 11.5 11.2 8.6",
    "stick": "M4.6 2.7Q7 2 9.4 2.7L9 6Q10.5 7 10.5 8Q7 7 3.5 8Q3.5 7 5 6ZM7 8V12",
    "shade": "M3.5 3.5H10.5M3 10Q7 3.5 11 10",
    "shade-toggled": "M3.5 3.5H10.5M3 7Q7 13.5 11 7",
    "minimize": "M2.8 7Q7 12 11.2 7",
    "maximize": "M2.8 8.5Q7 2 11.2 8.5",
    "restore": "M3 5.5Q7 11 11 5.5M4 11H10",
    "close": "M3.6 3.6Q7 8 10.4 10.4M10.4 3.6Q7 8 3.6 10.4",
}
PATHS["stick-toggled"] = PATHS["stick"]


def icon(action, state, dark, scale=1, frame=False):
    ink = "#b7d9df" if dark else "#193b43"
    bg = "#45403a" if dark else "#c9c3b9"
    if action == "close":
        ink = "#ffac91" if dark else "#883b2b"
    face = ""
    if state == "inactive":
        bg, ink = ("#373431", "#ada69d") if dark else ("#d5d1ca", "#706960")
    elif state in ("prelight", "pressed"):
        pressed = state == "pressed"
        key = "maximize" if action == "restore" else action
        color = FACES.get(key, FACES["default"])[2 * pressed + dark]
        radius = 6.2 if pressed else 7
        face = f'<circle cx="7" cy="7" r="{radius}" fill="{color}"/>'
        ink = "#392d26" if dark else "#ffffff"
    fill = ink if action == "stick-toggled" else "none"
    width = 1.45 if action.startswith("stick") else 1.6
    shape = (f'{face}<path d="{PATHS[action]}" fill="{fill}" stroke="{ink}" '
             f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')
    size = 14
    if frame:
        # Xfwm needs opaque edges. GTK draws on the application's header instead.
        size = 16
        shape = f'<rect width="16" height="16" fill="{bg}"/><g transform="translate(1 1)">{shape}</g>'
    dim = size * scale
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{dim}" height="{dim}" '
            f'viewBox="0 0 {size} {size}">{shape}</svg>\n').encode()


def apply_controls(files, folder, dark):
    for action in ("close", "maximize", "minimize", "restore"):
        for suffix, state in STATES.items():
            for scale in (1, 2):
                path = f"{folder}/titlebutton-{action}{suffix}{'@2' if scale == 2 else ''}.svg"
                assert path in files
                files[path] = icon(action, state, dark, scale)
    for action in PATHS:
        key = {"minimize": "hide", "restore": "maximize-toggled"}.get(action, action)
        for state in STATES.values():
            files[f"xfwm4/{key}-{state}.png"] = subprocess.check_output(
                ["rsvg-convert"], input=icon(action, state, dark, frame=True))
