#!/usr/bin/env python3
"""Generate the GTK4 scaffolding and build metadata from tokens.json.

The build is intentionally small and dependency free (stdlib only) so it can
run in CI and on a bare XFCE install. Output is deterministic: no timestamps,
stable ordering and files are only rewritten when their bytes change.
"""

import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
TOKENS_FILE = BASE / "tokens.json"
ACTIONS_FILE = BASE / "gtk-3.0" / "actions.css"
INDICATORS_FILE = BASE / "gtk-3.0" / "indicators.css"
TOOLS_DIR = BASE / "tools"
GTK4_DIR = BASE / "gtk-4.0"
DIST_DIR = BASE / "dist"
MANIFEST_FILE = TOOLS_DIR / "manifest.json"
CHECKSUMS_FILE = TOOLS_DIR / "checksums.sha256"
DIST_MANIFEST_FILE = DIST_DIR / "manifest.json"

VERSION = "1.5.0"
FORBIDDEN_CSS = ("shade(", "alpha(")


def load_tokens():
    with TOKENS_FILE.open(encoding="utf-8") as handle:
        tokens = json.load(handle)
    meta = tokens.get("meta", {})
    if meta.get("name") is None or meta.get("version") != VERSION:
        raise SystemExit("tokens.json must declare meta.name and meta.version=%s" % VERSION)
    return tokens


def hex_color(value):
    if not isinstance(value, str) or not value.startswith("#"):
        raise SystemExit("expected a hex colour literal, got %r" % (value,))
    cleaned = value.lower()
    if len(cleaned) not in (4, 7, 9):
        raise SystemExit("unsupported hex colour: %r" % (value,))
    int(cleaned[1:], 16)
    return cleaned


def dimension(value):
    number = value["value"]
    unit = value["unit"]
    if isinstance(number, float) and number.is_integer():
        number = int(number)
    return "%s%s" % (number, unit)


def shadow(value):
    return "%s %s %s %s %s" % (
        dimension(value["offsetX"]),
        dimension(value["offsetY"]),
        dimension(value["blur"]),
        dimension(value["spread"]),
        hex_color(value["color"]),
    )


def define(name, value):
    return "@define-color %s %s;" % (name, hex_color(value))


def standard_buttons(text, shadow, hover_shadow):
    """Inset edges keep the allocation stable across button states."""
    def buttons(state=""):
        suffix = ":not(.flat):not(.suggested-action):not(.destructive-action)" + state
        # Spin controls and title buttons also carry the image-button class.
        icons = "button.image-button:not(.up):not(.down):not(.titlebutton)"
        return f"button.text-button{suffix},\n{icons}{suffix} {{"

    return [
        buttons(),
        "  background-color: @button_surface;",
        f"  box-shadow: inset 0 0 0 1px {text}52, {shadow};",
        "  transition: background-color 160ms ease-in-out, box-shadow 160ms ease-in-out;",
        "}",
        ":not(windowcontrols) > button:not(.flat):not(.text-button):not(.image-button):not(.suggested-action)"
        ":not(.destructive-action):hover:not(:disabled):not(:active):not(:checked),",
        buttons(":hover:not(:disabled):not(:active):not(:checked)"),
        "  background-color: @button_hover;",
        "  color: @theme_text_color;",
        f"  box-shadow: inset 0 0 0 1px @control_focus, {hover_shadow};",
        "}",
        buttons(":active:not(:checked):not(:disabled)"),
        "  background-color: @theme_selected_bg_color;",
        "  color: @theme_selected_fg_color;",
        "  box-shadow: inset 0 0 0 1px @control_focus, inset 0 2px 3px rgba(0,0,0,0.24);",
        "}",
        buttons(":checked:not(:disabled)"),
        "  background-color: @theme_selected_bg_color;",
        "  color: @theme_selected_fg_color;",
        "  box-shadow: inset 0 0 0 1px @control_focus;",
        "}",
        buttons(":checked:hover:not(:disabled)"),
        "  box-shadow: inset 0 0 0 1px @theme_selected_fg_color;",
        "}",
        buttons(":checked:active:not(:disabled)"),
        "  box-shadow: inset 0 0 0 1px @control_focus, inset 0 2px 4px rgba(0,0,0,0.28);",
        "}",
        buttons(":checked:focus-visible:not(:disabled)"),
        "  outline-color: @theme_selected_fg_color;",
        "}",
        buttons(":disabled"),
        "  background-color: @theme_bg_color;",
        "  color: @disabled_control_text;",
        f"  box-shadow: inset 0 0 0 1px {text}38;",
        "}",
        buttons(":disabled:checked"),
        "  background-color: @progress_track;",
        "}",
        "",
    ]


def grouped_buttons(radius, text):
    """Share outer corners and hover feedback across GTK 4 button groups."""
    def buttons(state="", orientation=""):
        selector = (orientation + " > button:not(:only-child):not(.flat)"
                    ":not(.suggested-action):not(.destructive-action)" + state)
        return ".linked" + selector + ",\n.inline-toolbar" + selector + " {"

    return [
        buttons(),
        "  min-width: 26px;",
        "  min-height: 26px;",
        "  border-radius: 0;",
        "}",
        buttons(":not(:active):not(:checked):not(:disabled)"),
        "  background-color: @button_surface;",
        "  box-shadow: inset 0 0 0 1px %s47;" % text,
        "}",
        buttons(":first-child", ".horizontal"),
        f"  border-radius: {radius} 0 0 {radius};",
        "}",
        buttons(":last-child", ".horizontal"),
        f"  border-radius: 0 {radius} {radius} 0;",
        "}",
        buttons(":first-child:dir(rtl)", ".horizontal"),
        f"  border-radius: 0 {radius} {radius} 0;",
        "}",
        buttons(":last-child:dir(rtl)", ".horizontal"),
        f"  border-radius: {radius} 0 0 {radius};",
        "}",
        buttons(":first-child", ".vertical"),
        f"  border-radius: {radius} {radius} 0 0;",
        "}",
        buttons(":last-child", ".vertical"),
        f"  border-radius: 0 0 {radius} {radius};",
        "}",
        buttons(":hover:not(:disabled):not(:active):not(:checked)"),
        "  background-color: @button_hover;",
        "  box-shadow: inset 0 0 0 1px @control_focus;",
        "}",
        buttons(".image-button:disabled > image"),
        "  opacity: 0.55;",
        "}",
        "",
    ]


def calendar_styles(theme, radius, text):
    """GTK 4 exposes individual date labels inside the calendar grid."""
    return [
        define("calendar_other", theme["calendar-other"]["$value"]),
        "calendar.view {",
        "  background-color: @theme_base_color;",
        "  color: @theme_text_color;",
        f"  box-shadow: inset 0 0 0 1px {text}52;",
        f"  border-radius: {radius};",
        "  padding: 4px;",
        "}",
        "calendar > header {",
        "  padding-bottom: 3px;",
        f"  box-shadow: inset 0 -1px {text}26;",
        "}",
        "calendar > header > button { min-width: 22px; min-height: 22px; }",
        "calendar.view > header.horizontal > button.image-button:not(:hover):not(:active)"
        ":not(:checked):not(:disabled) {",
        "  background-color: transparent;",
        "  box-shadow: none;",
        "}",
        "calendar > grid > label.day-name:not(:disabled),",
        "calendar > grid > label.week-number:not(:disabled) { color: @control_focus; }",
        "calendar > grid > label.other-month { color: @calendar_other; }",
        f"calendar > grid > label.day-number {{ border-radius: {radius}; }}",
        "calendar > grid > label.day-number:checked { font-weight: bold; }",
        "calendar > grid > label.day-number.today:not(:selected):not(:disabled) {",
        "  box-shadow: inset 0 0 0 1px @control_focus;",
        "}",
        "calendar > grid > label.day-number:hover:not(:selected):not(:disabled) {",
        "  background-color: @button_hover;",
        "  color: @theme_text_color;",
        "}",
        "calendar:focus { outline: none; }",
        "calendar:focus > grid > label.day-number:focus:not(:selected) {",
        "  outline: 1px dashed @control_focus;",
        "  outline-offset: -2px;",
        "}",
        "calendar > grid > label.day-number:selected {",
        "  background-color: @theme_selected_bg_color;",
        "  color: @theme_selected_fg_color;",
        "}",
        "calendar > grid > label.day-number:selected:disabled {",
        "  background-color: @progress_track;",
        "  color: @disabled_control_text;",
        "}",
        "",
    ]


def validation_fields(theme):
    """Use an inset edge so focus never changes the field dimensions."""
    for role in ("warning", "error"):
        color = f"field_{role}"
        yield define(color, theme[f"field-{role}"]["$value"])
        yield f"entry.{role}:not(:disabled) > text,"
        yield f"spinbutton.{role}:not(:disabled) > text {{ color: @{color}; }}"
        yield f"entry.{role}:not(:disabled) selection,"
        yield f"spinbutton.{role}:not(:disabled) selection {{"
        yield "  color: @theme_selected_fg_color;"
        yield "  background-color: @theme_selected_bg_color;"
        yield "}"
        for state, width in (("", 1), (":focus-within", 2)):
            yield f"entry.{role}:not(:disabled){state},"
            yield f"spinbutton.{role}:not(:disabled){state} {{"
            if state:
                yield "  outline: none;"
            yield f"  box-shadow: inset 0 0 0 {width}px @{color};"
            yield "}"


def view_styles():
    """Share selection colors across GTK 4 data views and text controls."""
    return """
list, listview, columnview, textview, textview > text {
  background-color: @view_bg_color;
  color: @view_fg_color;
}
list > row, listview > row { padding: 5px 10px; }
columnview > listview > row { padding: 0; }
columnview > header > button, columnview > listview > row > cell {
  padding: 5px 10px;
}
columnview > header > button {
  background-color: @card_bg_color;
  color: @card_fg_color;
  border-radius: 0;
  box-shadow: inset 0 -1px @dialog_separator;
}
columnview > header > button:hover:not(:disabled) { background-color: @button_hover; }
list > row.activatable:hover:not(:selected):not(:disabled),
listview > row.activatable:hover:not(:selected):not(:disabled) {
  background-color: mix(@view_bg_color, @control_focus, 0.16);
}
list > row:selected:not(:disabled),
listview > row:selected:not(:disabled),
textview > text > selection, entry > text > selection,
spinbutton > text > selection, label > selection {
  background-color: @theme_selected_bg_color;
  color: @theme_selected_fg_color;
}
list > row:selected:focus-visible, listview > row:selected:focus-visible {
  outline-color: @theme_selected_fg_color;
}
dropdown popover listview { background-color: @popover_bg_color; }
dropdown popover row > box { border-spacing: 12px; }
filechooser list.navigation-sidebar { background-color: @sidebar_bg_color; }
filechooser row.sidebar-row { padding: 5px 4px; }
filechooser label.sidebar-label { margin: 0 4px; }
filechooser pathbar button > image { margin: 0 5px; }
filechooser pathbar button > box { border-spacing: 5px; }
""".strip().splitlines()


def window_controls(mode):
    """Reuse the variant's vector decorations at every display scale."""
    folder = "title-buttons-dark" if mode == "dark" else "title-buttons"
    actions = ("minimize", "maximize", "close")
    buttons = ["windowcontrols button." + action for action in actions]
    yield "headerbar { min-height: 34px; }"
    yield "windowcontrols { margin: 0 6px; }"
    yield ", ".join(buttons) + " {"
    yield "  min-width: 22px;"
    yield "  min-height: 24px;"
    yield "  padding: 0;"
    yield "  border: none;"
    yield "  box-shadow: none;"
    yield "  background-color: transparent;"
    yield "  background-position: center;"
    yield "  background-size: 14px 14px;"
    yield "  background-repeat: no-repeat;"
    yield "}"
    yield ", ".join(button + " > image" for button in buttons) + " { opacity: 0; }"
    for action in (*actions, "restore"):
        selector = ("window.maximized windowcontrols button.maximize" if action == "restore"
                    else "windowcontrols button." + action)
        for state, suffix in (("", ""), (":backdrop", "-backdrop"),
                              (":hover", "-hover"), (":active", "-active")):
            asset = f"../gtk-3.0/theme-graphics/{folder}/titlebutton-{action}{suffix}"
            if state == ":hover":
                yield selector + ":focus:focus-visible,"
            yield f'{selector}{state} {{ background-image: -gtk-scaled(url("{asset}.svg"), url("{asset}@2.svg")); }}'
    yield ""


def build_css(tokens, mode):
    theme = tokens["theme"][mode]
    colors = tokens["color"]
    status = colors["status"]
    radius = tokens["radius"]
    spacing = tokens["spacing"]
    shadows = tokens["shadow"]

    background = hex_color(theme["background"]["$value"])
    surface = hex_color(theme["surface"]["$value"])
    raised = hex_color(theme["surface-raised"]["$value"])
    text = hex_color(theme["text"]["$value"])
    muted = hex_color(theme["text-muted"]["$value"])
    accent = hex_color(theme["accent"]["$value"])
    accent_fg = hex_color(theme["accent-fg"]["$value"])
    focus = accent if mode == "light" else hex_color(colors["teal"]["300"]["$value"])
    border = hex_color(theme["border"]["$value"])

    e1 = shadow(shadows["e1"]["$value"])
    e2 = shadow(shadows["e2"]["$value"])
    e3 = shadow(shadows["e3"]["$value"])
    popup_shadow = (
        "0 4px 10px rgba(25,22,19,0.20), 0 1px 3px rgba(25,22,19,0.13)"
        if mode == "light" else
        "0 4px 10px rgba(0,0,0,0.38), 0 1px 3px rgba(0,0,0,0.25)"
    )
    # Match GTK 3's frame extents in both focus states.
    dialog_shadow, dialog_backdrop = (
        ("0 5px 14px rgba(25,22,19,0.22), 0 2px 4px rgba(25,22,19,0.10)",
         "0 5px 14px rgba(25,22,19,0.07)")
        if mode == "light" else
        ("0 5px 14px rgba(0,0,0,0.36), 0 2px 4px rgba(0,0,0,0.20)",
         "0 5px 14px rgba(0,0,0,0.13)")
    )
    popup_border = "@borders" if mode == "light" else f"{text}42"

    sm = dimension(radius["sm"]["$value"])
    md = dimension(radius["md"]["$value"])
    pill = dimension(radius["pill"]["$value"])

    lines = [
        "/* Generated by tools/build.py from tokens.json. Do not edit by hand. */",
        "/* Duna Teal %s - GTK4 %s */" % (VERSION, mode),
        "",
        "/* libadwaita compatible aliases */",
        define("button_surface", surface if mode == "light" else raised),
        define("button_hover", theme["button-hover"]["$value"]),
        define("accent_color", accent),
        define("accent_bg_color", accent),
        define("accent_fg_color", accent_fg),
        define("destructive_color", status["error"]["$value"]),
        define("destructive_bg_color", status["error"]["$value"]),
        define("destructive_fg_color", "#e2e0db"),
        define("success_color", status["success"]["$value"]),
        define("success_bg_color", status["success"]["$value"]),
        define("success_fg_color", status["success-fg"]["$value"]),
        define("warning_color", status["warning"]["$value"]),
        define("warning_bg_color", status["warning"]["$value"]),
        define("warning_fg_color", status["warning-fg"]["$value"]),
        define("error_color", status["error"]["$value"]),
        define("error_bg_color", status["error"]["$value"]),
        define("error_fg_color", "#e2e0db"),
        define("window_bg_color", background),
        define("window_fg_color", text),
        define("view_bg_color", surface),
        define("view_fg_color", text),
        define("headerbar_bg_color", surface),
        define("headerbar_fg_color", text),
        define("card_bg_color", raised),
        define("card_fg_color", text),
        define("popover_bg_color", raised),
        define("popover_fg_color", text),
        define("dialog_bg_color", background),
        define("dialog_fg_color", text),
        define("dialog_separator", text + "38"),
        define("sidebar_bg_color", background),
        define("sidebar_fg_color", text),
        define("thumbnail_bg_color", surface),
        define("thumbnail_fg_color", text),
        define("shade_color", border),
        define("borders", border),
        define("theme_bg_color", background),
        define("theme_fg_color", text),
        define("theme_base_color", surface),
        define("placeholder_text_color", theme["placeholder"]["$value"]),
        define("theme_text_color", text),
        define("theme_selected_bg_color", accent),
        define("theme_selected_fg_color", accent_fg),
        "",
        ":focus:focus-visible, entry:focus-within, spinbutton:focus-within {",
        "  outline-color: %s;" % focus,
        "  outline-style: solid;",
        "  outline-width: 2px;",
        "  outline-offset: -3px;",
        "}",
        "",
        "window, .background {",
        "  background-color: %s;" % background,
        "  color: %s;" % text,
        "}",
        "",
        # Preserve the parent foreground on selections and highlighted rows.
        "label > link, button.link > label { text-decoration-line: underline; }",
        "",
        "headerbar {",
        "  background-color: %s;" % surface,
        "  color: %s;" % text,
        "  border-bottom: 1px solid %s;" % border,
        "}",
        "",
        "button {",
        "  border-radius: %s;" % sm,
        "  box-shadow: %s;" % e1,
        "}",
        "",
        "button.text-button:not(.flat):not(.image-button) {",
        "  min-height: 26px;",
        "  padding: 1px 10px;",
        "}",
        "",
        "button.flat:hover:not(:disabled):not(:active),",
        ":not(windowcontrols) > button:not(.text-button):not(.image-button):hover:not(:disabled):not(:active) {",
        "  box-shadow: %s;" % e2,
        "}",
        *standard_buttons(text, e1, e2),
        *grouped_buttons(sm, text),
        *window_controls(mode),
        "entry, spinbutton {",
        "  border-radius: %s;" % sm,
        "  background-color: %s;" % surface,
        "  color: %s;" % text,
        "}",
        "",
        "entry > text > placeholder, searchentry > text > placeholder {",
        "  color: @placeholder_text_color;",
        "}",
        "",
        "entry:not(.flat), spinbutton {",
        "  transition: box-shadow 140ms ease-out;",
        f"  box-shadow: inset 0 0 0 1px {text}66;",
        "}",
        "entry:not(.flat) {",
        "  min-height: 28px;",
        "  padding: 0 8px;",
        "}",
        "entry:not(.flat):focus-within, spinbutton:focus-within { outline-offset: -2px; }",
        "entry > text:focus:focus-visible, spinbutton > text:focus:focus-visible { outline: none; }",
        "spinbutton.horizontal { min-height: 28px; }",
        "spinbutton.horizontal > text { padding: 0 5px 0 6px; }",
        "spinbutton.horizontal:dir(rtl) > text { padding: 0 6px 0 5px; }",
        "spinbutton.horizontal > button {",
        "  min-width: 24px;",
        "  border-radius: 0;",
        "  margin: 1px 0;",
        f"  box-shadow: inset 1px 0 {text}40;",
        "}",
        "spinbutton.horizontal > button:last-child {",
        "  margin-right: 1px;",
        f"  border-radius: 0 {sm} {sm} 0;",
        "}",
        "spinbutton.horizontal > button:first-child {",
        "  margin-left: 1px;",
        f"  border-radius: {sm} 0 0 {sm};",
        "}",
        "spinbutton.horizontal:dir(rtl) > button {",
        f"  box-shadow: inset -1px 0 {text}40;",
        "}",
        "spinbutton.horizontal > button:hover:not(:disabled) { background-color: @button_hover; }",
        "spinbutton.horizontal > button:active:not(:disabled) {",
        "  background-color: @theme_selected_bg_color;",
        "  color: @theme_selected_fg_color;",
        "}",
        "",
        "notebook > header {",
        f"  background-color: {surface}80;",
        "}",
        "notebook > header.top > tabs {",
        f"  border-top: 1px solid {text}26;",
        f"  border-bottom: 1px solid {text}26;",
        "}",
        "notebook > header > tabs > tab {",
        "  min-height: 26px;",
        "  margin: 3px 2px;",
        "  padding: 0 12px;",
        "  border-radius: 6px;",
        "}",
        "notebook > header > tabs > tab:hover:not(:checked):not(:disabled) {",
        f"  background-image: image({focus}38);",
        f"  box-shadow: inset 0 0 0 1px {focus}8c;",
        "}",
        "notebook:focus:focus-visible { outline: none; }",
        "notebook:focus > header > tabs > tab:checked {",
        "  outline: 1px solid @theme_selected_fg_color;",
        "  outline-offset: -3px;",
        "}",
        "",
        "notebook > header tab button.flat:not(:disabled) {",
        "  min-width: 20px;",
        "  min-height: 20px;",
        "  padding: 1px;",
        "  box-shadow: none;",
        f"  color: {text}b0;",
        "  border-radius: 5px;",
        "}",
        "",
        "notebook > header tab button.flat:hover:not(:disabled) {",
        "  color: @theme_text_color;",
        f"  background-color: {text}1a;",
        "}",
        "",
        "notebook > header tab:checked button.flat:not(:disabled) {",
        f"  color: {accent_fg}d1;",
        "}",
        "",
        "notebook > header tab:checked button.flat:hover:not(:disabled) {",
        "  color: @theme_selected_fg_color;",
        "  background-color: rgba(0,0,0,0.19);",
        "}",
        "",
        f"headerbar label.title:backdrop {{ color: {text}db; }}",
        *view_styles(),
        "",
        "stacksidebar row { padding: 8px 20px; }",
        "stacksidebar row:hover:not(:selected):not(:disabled) {",
        f"  background-color: {accent}26;",
        "}",
        "stacksidebar row:selected:not(:disabled) {",
        "  background-color: @theme_selected_bg_color;",
        "  color: @theme_selected_fg_color;",
        "}",
        "",
        # The outer surface overlaps the menu button. Only contents should paint.
        "popover.menu.background { background-color: transparent; }",
        "popover.menu > contents {",
        "  padding: 4px 0;",
        "}",
        "",
        "popover.menu modelbutton {",
        "  padding: 4px 10px;",
        "  margin: 1px 6px;",
        "  border-radius: 6px;",
        "}",
        "",
        "popover.menu modelbutton accelerator {",
        f"  color: {text}de;",
        "  font-size: 0.92em;",
        "}",
        "",
        "popover.menu modelbutton accelerator:dir(ltr) { margin-left: 28px; }",
        "popover.menu modelbutton accelerator:dir(rtl) { margin-right: 28px; }",
        "popover.menu modelbutton:hover:not(:disabled) accelerator { color: @theme_selected_fg_color; }",
        define("menu_disabled_fg", muted),
        "popover.menu modelbutton:disabled label,",
        "popover.menu modelbutton:disabled accelerator { color: @menu_disabled_fg; }",
        "",
        "popover.menu modelbutton arrow {",
        "  min-width: 16px;",
        "  min-height: 16px;",
        "}",
        'popover.menu modelbutton arrow.right { -gtk-icon-source: -gtk-icontheme("pan-end-symbolic"); }',
        'popover.menu modelbutton arrow.left { -gtk-icon-source: -gtk-icontheme("pan-start-symbolic"); }',
        "",
        "popover.menu separator.horizontal {",
        "  margin: 4px 16px;",
        "  min-height: 1px;",
        f"  background-color: {text}26;",
        "}",
        "",
        "notebook > header > tabs > tab:checked,",
        "popover.menu modelbutton:hover:not(:disabled) {",
        "  background-color: @theme_selected_bg_color;",
        "  color: @theme_selected_fg_color;",
        "}",
        "",
        # Xfwm does not always expose the tiled state for ordinary windows.
        "window.dialog.csd {",
        "  border-radius: 9px;",
        f"  box-shadow: {dialog_shadow}, 0 0 0 1px {focus}7a;",
        "}",
        "window.dialog.csd:backdrop {",
        f"  box-shadow: {dialog_backdrop}, 0 0 0 1px {text}2b;",
        "}",
        "window.dialog.csd.maximized, window.dialog.csd.fullscreen,",
        "window.dialog.csd.tiled, window.dialog.csd.tiled-left, window.dialog.csd.tiled-right,",
        "window.dialog.csd.tiled-top, window.dialog.csd.tiled-bottom {",
        "  border-radius: 0;",
        "  box-shadow: none;",
        "}",
        "window.dialog > headerbar { padding: 5px 8px; }",
        "window.dialog.message .dialog-vbox > box:first-child { padding: 14px 12px 18px; }",
        "window.dialog.message label.title { font-size: 1.15em; font-weight: bold; }",
        "window.dialog .dialog-action-area > button.text-button { min-height: 28px; min-width: 62px; }",
        "",
        "tooltip, tooltip.background {",
        "  background-color: @popover_bg_color;",
        "  color: @popover_fg_color;",
        f"  border: 1px solid {focus}a6;",
        "  border-radius: %s;" % md,
        "  padding: 9px 12px;",
        "}",
        "",
        "popover > contents {",
        "  background-color: @popover_bg_color;",
        "  color: @popover_fg_color;",
        f"  border: 1px solid {popup_border};",
        "  border-radius: %s;" % md,
        f"  box-shadow: {popup_shadow};",
        "}",
        "",
        ".card {",
        "  border-radius: %s;" % md,
        "  box-shadow: %s;" % e3,
        "}",
        "",
        ".pill, .circular {",
        "  border-radius: %s;" % pill,
        "}",
        "",
        "label:disabled, .dim-label {",
        "  color: %s;" % muted,
        "}",
        "",
        "/* Shared GTK 3 and GTK 4 controls */",
        define("text_color", text),
        define("color_accent", accent),
        define("control_focus", focus),
        define("selected_text_color", accent_fg),
        define("disabled_control_text", theme.get("disabled-control-text", theme["text-muted"])["$value"]),
        "label.dim-label:not(:disabled), label.separator:not(:disabled) {",
        "  color: @disabled_control_text;",
        "}",
        ":selected label.dim-label, :selected label.separator,",
        "button label.dim-label, tooltip label.dim-label { color: inherit; }",
        define("disabled_text_color", theme["control-muted"]["$value"]),
        define("progress_track", theme["progress-track"]["$value"]),
        ACTIONS_FILE.read_text(encoding="utf-8").rstrip(),
        define("flat_suggested", theme["flat-suggested"]["$value"]),
        define("flat_destructive", theme["flat-destructive"]["$value"]),
        "button.text-button.flat.suggested-action:not(:disabled) { color: @flat_suggested; }",
        "button.text-button.flat.destructive-action:not(:disabled) { color: @flat_destructive; }",
        "button.text-button.flat.suggested-action:hover:not(:disabled) {",
        f"  background-color: {theme['flat-suggested']['$value']}17;",
        "}",
        "button.text-button.flat.destructive-action:hover:not(:disabled) {",
        f"  background-color: {theme['flat-destructive']['$value']}17;",
        "}",
        "button.text-button.flat.suggested-action:active:not(:disabled),",
        "button.text-button.flat.suggested-action:checked:not(:disabled) {",
        "  background-color: @color_accent; color: white;",
        "}",
        "button.text-button.flat.destructive-action:active:not(:disabled),",
        "button.text-button.flat.destructive-action:checked:not(:disabled) {",
        "  background-color: @dialog_danger; color: white;",
        "}",
        "button.text-button:not(.flat).suggested-action:disabled,",
        "button.text-button:not(.flat).destructive-action:disabled {",
        "  box-shadow: inset 0 0 0 1px %s47;" % text,
        "}",
        "button.text-button:not(.flat).suggested-action:focus-visible:not(:disabled),",
        "button.text-button:not(.flat).destructive-action:focus-visible:not(:disabled) {",
        "  outline: 1px solid #fff;",
        "  outline-offset: -3px;",
        "}",
        INDICATORS_FILE.read_text(encoding="utf-8").rstrip(),
        "scale { padding: 12px; }",
        "scale value { margin: 4px; }",
        "entry:not(.flat):not(.error):not(.warning):hover:not(:disabled):not(:focus-within),",
        "spinbutton:not(.error):not(.warning):hover:not(:disabled):not(:focus-within) {",
        "  box-shadow: inset 0 0 0 1px @control_focus;",
        "}",
        *calendar_styles(theme, sm, text),
        *validation_fields(theme),
        "entry:not(.flat):disabled, spinbutton:disabled {",
        "  background-color: @theme_bg_color;",
        f"  box-shadow: inset 0 0 0 1px {text}38;",
        "}",
        "entry:disabled > text, spinbutton:disabled > text, spinbutton:disabled > button {",
        "  color: @disabled_control_text;",
        "}",
        "switch:focus-visible { outline-offset: 1px; }",
        "checkbutton > radio {",
        "  min-width: 14px;",
        "  min-height: 14px;",
        "  border-radius: 50%;",
        "  border: 1px solid @disabled_text_color;",
        "  background-color: @theme_base_color;",
        "}",
        "checkbutton > radio:checked {",
        "  border-color: @control_focus;",
        "  background-color: @selected_text_color;",
        "  box-shadow: inset 0 0 0 4px @color_accent;",
        "}",
        "checkbutton > radio:disabled { background-color: @progress_track; border-color: @disabled_control_text; }",
        "checkbutton > radio:checked:disabled {",
        "  background-color: @theme_base_color;",
        "  border-color: @disabled_text_color;",
        "  box-shadow: inset 0 0 0 4px @disabled_text_color;",
        "}",
        "checkbutton > label { margin: 0 6px; }",
        "dropdown > button {",
        "  transition: border-color 140ms ease-out;",
        "  min-height: 26px;",
        "  padding: 1px 8px;",
        "  border: 1px solid @borders;",
        "  background-color: @card_bg_color;",
        "}",
        "dropdown > button:hover:not(:disabled) { border-color: @control_focus; }",
        "dropdown > button:disabled { background-color: @theme_bg_color; box-shadow: none; }",
        "dropdown arrow {",
        "  min-width: 16px;",
        "  min-height: 16px;",
        "  margin: 0 4px;",
        '  -gtk-icon-source: -gtk-icontheme("pan-down-symbolic");',
        "}",
        "switch image { color: transparent; }",
        "checkbutton > check { -gtk-icon-size: 12px; }",
        'checkbutton > check:checked { -gtk-icon-source: -gtk-icontheme("object-select-symbolic"); }',
        'checkbutton > check:indeterminate { -gtk-icon-transform: scale(0.75); -gtk-icon-source: -gtk-icontheme("list-remove-symbolic"); }',
        "",
        "/* spacing unit: %s */" % dimension(spacing["unit"]["$value"]),
        "",
    ]
    css = "\n".join(lines)
    for forbidden in FORBIDDEN_CSS:
        if forbidden in css:
            raise SystemExit("generated CSS contains forbidden call %s" % forbidden)
    return css


def write_if_changed(path, content):
    data = content.encode("utf-8")
    if path.exists() and path.read_bytes() == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    tokens = load_tokens()

    write_if_changed(GTK4_DIR / "gtk.css", build_css(tokens, "light"))
    write_if_changed(GTK4_DIR / "gtk-dark.css", build_css(tokens, "dark"))

    tracked = [
        TOKENS_FILE,
        ACTIONS_FILE,
        INDICATORS_FILE,
        BASE / "tools" / "build.py",
        GTK4_DIR / "gtk.css",
        GTK4_DIR / "gtk-dark.css",
    ]

    files = []
    for path in sorted(tracked, key=lambda item: item.relative_to(BASE).as_posix()):
        relative = path.relative_to(BASE).as_posix()
        files.append({
            "path": relative,
            "sha256": digest(path),
            "bytes": path.stat().st_size,
        })

    manifest = {
        "name": tokens["meta"]["name"],
        "version": tokens["meta"]["version"],
        "generator": "tools/build.py",
        "tokens": "tokens.json",
        "outputs": ["gtk-4.0/gtk.css", "gtk-4.0/gtk-dark.css"],
        "files": files,
    }
    manifest_text = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    write_if_changed(MANIFEST_FILE, manifest_text)

    checksums = "".join("%s  %s\n" % (entry["sha256"], entry["path"]) for entry in files)
    write_if_changed(CHECKSUMS_FILE, checksums)

    write_if_changed(DIST_MANIFEST_FILE, manifest_text)

    print("Built %s %s" % (manifest["name"], manifest["version"]))
    print("  gtk-4.0/gtk.css, gtk-4.0/gtk-dark.css")
    print("  tools/manifest.json, tools/checksums.sha256")
    print("  dist/manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
