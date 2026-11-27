#!/usr/bin/env python3
"""
Antigravity Prism — Single-source-of-truth theme builder for VS Code & IntelliJ IDEA.

Generates:
  1. VS Code theme extension source (`vscode/`) + installable `.vsix` (`dist/antigravity-prism-vscode-1.0.0.vsix`)
  2. IntelliJ IDEA UI theme plugin source (`idea/`) + installable `.jar` (`dist/antigravity-prism-idea-1.0.0.jar`)
     + standalone `.icls` editor color schemes (`idea/schemes/`)
"""

from __future__ import annotations

import json
import os
import struct
import xml.etree.ElementTree as ET
import zipfile
import zlib
from pathlib import Path

VERSION = "1.0.0"
PUBLISHER = "antigravity-prism"
ROOT = Path(__file__).resolve().parent
VSCODE_DIR = ROOT / "vscode"
IDEA_DIR = ROOT / "idea"
DIST_DIR = ROOT / "dist"


# ---------------------------------------------------------------------------
# Color Palette Definitions (Eye-Care Tuned from Antigravity Terminal DNA)
# ---------------------------------------------------------------------------

VARIANTS = {
    "obsidian": {
        "id": "antigravity-prism-obsidian",
        "label": "Antigravity Prism Obsidian",
        "short": "Obsidian",
        "desc": "Balanced anti-halation obsidian slate (recommended for daily coding)",
        # Surfaces
        "bg_editor": "#121318",
        "bg_sidebar": "#0D0E12",
        "bg_titlebar": "#0A0B0E",
        "bg_panel": "#0E0F14",
        "bg_input": "#161820",
        "bg_elevated": "#171922",
        "bg_active_line": "#191B24",
        "bg_hover": "#1D202B",
        "bg_selection": "#26314A",
        "bg_selection_inactive": "#1D2436",
        "bg_find": "#3A3122",
        "bg_find_match": "#293954",
        "bg_inlay": "#171923",
        "border": "#1E212C",
        "border_subtle": "#181A23",
        "border_focus": "#5E79C2",
        # Foregrounds
        "fg": "#D4D7E2",
        "fg_dim": "#9AA1B8",
        "fg_muted": "#7B8299",
        "fg_comment": "#687088",
        "fg_line_num": "#464C60",
        "fg_line_num_active": "#9AA3BD",
        "fg_inlay": "#6D748D",
        # Signature Prism Syntax Accents (perceptually uniform lightness)
        "kw": "#A792EA",        # Lavender Purple (~/Desktop)
        "fn": "#89A8F2",        # Periwinkle Blue (Antigravity CLI)
        "str": "#86CA72",       # Matcha Leaf Green (Prompt user)
        "type": "#E6AE65",      # Warm Amber (Logo peak)
        "anno": "#E2826B",      # Soft Coral (Logo top-right, numbers/annotations)
        "prop": "#72C2D4",      # Ice Cyan (Logo prism bottom, fields/constants/type params)
        "err": "#E06C75",       # Soft Crimson (errors, calm not neon)
        "warn": "#E0AC5C",      # Soft Gold
        "info": "#7DA0EC",      # Soft Cornflower
        # Diff / Git
        "git_add": "#7BC269",
        "git_mod": "#E0AC5C",
        "git_del": "#D97078",
        "diff_add_bg": "#1B2B20",
        "diff_del_bg": "#2D1C21",
        "diff_mod_bg": "#292319",
        # Terminal ANSI 16 (harmonized with screenshot)
        "ansi": {
            "black": "#181A22",
            "red": "#DF7575",
            "green": "#84C86E",
            "yellow": "#E5AE64",
            "blue": "#7D9EEF",
            "magenta": "#A892EB",
            "cyan": "#6EC0D2",
            "white": "#C9CDD9",
            "brightBlack": "#5B6278",
            "brightRed": "#EB8B8B",
            "brightGreen": "#98D684",
            "brightYellow": "#F0BF7B",
            "brightBlue": "#98B4F7",
            "brightMagenta": "#BCA8F5",
            "brightCyan": "#87D2E2",
            "brightWhite": "#E4E7F0",
        },
    },
    "deep": {
        "id": "antigravity-prism-deep",
        "label": "Antigravity Prism Deep",
        "short": "Deep",
        "desc": "Low-glare OLED dark closest to the native terminal background",
        "bg_editor": "#0E0F13",
        "bg_sidebar": "#0A0B0E",
        "bg_titlebar": "#08090B",
        "bg_panel": "#0B0C10",
        "bg_input": "#13151B",
        "bg_elevated": "#14161D",
        "bg_active_line": "#151720",
        "bg_hover": "#191C26",
        "bg_selection": "#222C42",
        "bg_selection_inactive": "#181F30",
        "bg_find": "#332A1C",
        "bg_find_match": "#24324A",
        "bg_inlay": "#14161E",
        "border": "#191C26",
        "border_subtle": "#14161E",
        "border_focus": "#5570B8",
        "fg": "#C8CCD8",
        "fg_dim": "#8E95AC",
        "fg_muted": "#727990",
        "fg_comment": "#5E657B",
        "fg_line_num": "#3E4456",
        "fg_line_num_active": "#8D96B2",
        "fg_inlay": "#646B82",
        "kw": "#9E8AE0",
        "fn": "#809EE8",
        "str": "#7EC06A",
        "type": "#DCA45C",
        "anno": "#D87A64",
        "prop": "#6AB8CA",
        "err": "#D6656E",
        "warn": "#D6A356",
        "info": "#7496E2",
        "git_add": "#73B862",
        "git_mod": "#D6A356",
        "git_del": "#CE6870",
        "diff_add_bg": "#16241B",
        "diff_del_bg": "#26171C",
        "diff_mod_bg": "#231E15",
        "ansi": {
            "black": "#14161C",
            "red": "#D56E6E",
            "green": "#7CBF68",
            "yellow": "#DBA45C",
            "blue": "#7595E5",
            "magenta": "#9E8AE0",
            "cyan": "#66B6C8",
            "white": "#BFC4D1",
            "brightBlack": "#52596E",
            "brightRed": "#E08282",
            "brightGreen": "#8FCE7D",
            "brightYellow": "#E6B672",
            "brightBlue": "#8EA9EE",
            "brightMagenta": "#B29EEB",
            "brightCyan": "#7EC8D8",
            "brightWhite": "#D8DCE8",
        },
    },
    "mist": {
        "id": "antigravity-prism-mist",
        "label": "Antigravity Prism Mist",
        "short": "Mist",
        "desc": "Soft lifted mist-slate engineered for marathon reading sessions",
        "bg_editor": "#181A22",
        "bg_sidebar": "#13151C",
        "bg_titlebar": "#101218",
        "bg_panel": "#14161E",
        "bg_input": "#1D202A",
        "bg_elevated": "#1E212B",
        "bg_active_line": "#20232E",
        "bg_hover": "#252936",
        "bg_selection": "#2D3954",
        "bg_selection_inactive": "#232B3E",
        "bg_find": "#423828",
        "bg_find_match": "#30415E",
        "bg_inlay": "#1E212C",
        "border": "#262A38",
        "border_subtle": "#1F222E",
        "border_focus": "#6B86CF",
        "fg": "#D6DAE5",
        "fg_dim": "#A1A8BF",
        "fg_muted": "#838AA2",
        "fg_comment": "#6F7790",
        "fg_line_num": "#4F566C",
        "fg_line_num_active": "#A2ABC4",
        "fg_inlay": "#767E96",
        "kw": "#AE9AEF",
        "fn": "#8FAEF5",
        "str": "#8CCE79",
        "type": "#E9B570",
        "anno": "#E68A74",
        "prop": "#7BC8D9",
        "err": "#E4757E",
        "warn": "#E5B466",
        "info": "#85A7F0",
        "git_add": "#82C970",
        "git_mod": "#E5B466",
        "git_del": "#DF7880",
        "diff_add_bg": "#213327",
        "diff_del_bg": "#352228",
        "diff_mod_bg": "#312B1F",
        "ansi": {
            "black": "#1E212B",
            "red": "#E37D7D",
            "green": "#8CCE79",
            "yellow": "#E9B570",
            "blue": "#85A7F0",
            "magenta": "#AE9AEF",
            "cyan": "#7BC8D9",
            "white": "#CFD4E0",
            "brightBlack": "#646C84",
            "brightRed": "#EE9494",
            "brightGreen": "#9FDA8E",
            "brightYellow": "#F2C686",
            "brightBlue": "#A1BCFA",
            "brightMagenta": "#C2B0F7",
            "brightCyan": "#92D7E6",
            "brightWhite": "#E8EBF4",
        },
    },
}


def strip_hash(hex_color: str) -> str:
    return hex_color.lstrip("#").lower()


def with_alpha(hex_color: str, alpha_hex: str) -> str:
    return f"{hex_color}{alpha_hex}"


# ---------------------------------------------------------------------------
# Pure-Python Crisp PNG Icon Generator (128x128 Pixel Prism "A")
# ---------------------------------------------------------------------------

def generate_prism_png(path: Path, size: int = 128) -> None:
    """Generate a crisp 128x128 PNG icon of the Antigravity pixel prism on obsidian bg."""
    bg = (18, 19, 24, 255)
    grid = [
        "....OO....",
        "...OOC....",
        "..OOCPP...",
        "..GGOBB...",
        ".GGGBBBB..",
        ".GGBBBBBB.",
        ".GG....BB.",
        "CC......BB",
        "CC......BB",
    ]
    palette = {
        ".": bg,
        "O": (230, 174, 101, 255),  # Amber
        "C": (226, 130, 107, 255),  # Coral (top) / override bottom-left cyan below
        "P": (167, 146, 234, 255),  # Lavender
        "G": (134, 202, 114, 255),  # Matcha green
        "B": (137, 168, 242, 255),  # Periwinkle blue
    }
    cyan = (114, 194, 212, 255)

    # Rounded square dark background with subtle border
    pixels = bytearray(size * size * 4)
    cell = 9
    ox = (size - 10 * cell) // 2
    oy = (size - 9 * cell) // 2

    for y in range(size):
        for x in range(size):
            r, g, b, a = bg
            # Subtle 2px outer border
            if x < 2 or y < 2 or x >= size - 2 or y >= size - 2:
                r, g, b = (30, 33, 44)
            # Check pixel art grid
            gx = (x - ox) // cell
            gy = (y - oy) // cell
            if 0 <= gx < 10 and 0 <= gy < 9:
                lx = (x - ox) % cell
                ly = (y - oy) % cell
                ch = grid[gy][gx]
                if ch != "." and lx < cell - 1 and ly < cell - 1:
                    if ch == "C" and gy >= 7:
                        r, g, b, a = cyan
                    else:
                        r, g, b, a = palette[ch]
            idx = (y * size + x) * 4
            pixels[idx:idx + 4] = bytes((r, g, b, a))

    def png_chunk(chunk_type: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)

    raw = bytearray()
    stride = size * 4
    for y in range(size):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + png_chunk(b"IEND", b"")
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def generate_prism_svg(path: Path) -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 40 40">
  <rect width="40" height="40" rx="8" fill="#121318" stroke="#1E212C" stroke-width="1.5"/>
  <g transform="translate(5, 6)">
    <rect x="12" y="0" width="6" height="3" rx="0.6" fill="#E6AE65"/>
    <rect x="9" y="3" width="6" height="3" rx="0.6" fill="#E6AE65"/>
    <rect x="15" y="3" width="3" height="3" rx="0.6" fill="#E2826B"/>
    <rect x="6" y="6" width="6" height="3" rx="0.6" fill="#E6AE65"/>
    <rect x="12" y="6" width="3" height="3" rx="0.6" fill="#E2826B"/>
    <rect x="15" y="6" width="6" height="3" rx="0.6" fill="#A792EA"/>
    <rect x="6" y="9" width="6" height="3" rx="0.6" fill="#86CA72"/>
    <rect x="12" y="9" width="3" height="3" rx="0.6" fill="#E6AE65"/>
    <rect x="15" y="9" width="6" height="3" rx="0.6" fill="#89A8F2"/>
    <rect x="3" y="12" width="9" height="3" rx="0.6" fill="#86CA72"/>
    <rect x="12" y="12" width="12" height="3" rx="0.6" fill="#89A8F2"/>
    <rect x="3" y="15" width="6" height="3" rx="0.6" fill="#86CA72"/>
    <rect x="9" y="15" width="18" height="3" rx="0.6" fill="#89A8F2"/>
    <rect x="3" y="18" width="6" height="3" rx="0.6" fill="#86CA72"/>
    <rect x="21" y="18" width="6" height="3" rx="0.6" fill="#89A8F2"/>
    <rect x="0" y="21" width="6" height="6" rx="0.6" fill="#72C2D4"/>
    <rect x="24" y="21" width="6" height="6" rx="0.6" fill="#89A8F2"/>
  </g>
</svg>
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# 1. VS Code Theme Builder
# ---------------------------------------------------------------------------

def build_vscode_theme(v: dict) -> dict:
    a = v["ansi"]
    return {
        "$schema": "vscode://schemas/color-theme",
        "name": v["label"],
        "type": "dark",
        "semanticHighlighting": True,
        "colors": {
            # Base
            "focusBorder": v["border_focus"],
            "foreground": v["fg"],
            "disabledForeground": v["fg_comment"],
            "widget.border": v["border"],
            "widget.shadow": "#00000048",
            "selection.background": with_alpha(v["fn"], "38"),
            "descriptionForeground": v["fg_dim"],
            "errorForeground": v["err"],
            "icon.foreground": v["fg_dim"],
            "sash.hoverBorder": v["fn"],

            # Text
            "textLink.foreground": v["fn"],
            "textLink.activeForeground": a["brightBlue"],
            "textCodeBlock.background": v["bg_sidebar"],
            "textBlockQuote.background": v["bg_sidebar"],
            "textBlockQuote.border": v["fn"],
            "textPreformat.foreground": v["type"],
            "textSeparator.foreground": v["border"],

            # Title Bar & Activity Bar & Side Bar
            "titleBar.activeBackground": v["bg_titlebar"],
            "titleBar.activeForeground": v["fg_dim"],
            "titleBar.inactiveBackground": v["bg_titlebar"],
            "titleBar.inactiveForeground": v["fg_comment"],
            "titleBar.border": v["border_subtle"],

            "activityBar.background": v["bg_titlebar"],
            "activityBar.foreground": v["fg"],
            "activityBar.inactiveForeground": v["fg_comment"],
            "activityBar.border": v["border_subtle"],
            "activityBar.activeBorder": v["fn"],
            "activityBarBadge.background": v["fn"],
            "activityBarBadge.foreground": v["bg_titlebar"],

            "sideBar.background": v["bg_sidebar"],
            "sideBar.foreground": v["fg_dim"],
            "sideBar.border": v["border"],
            "sideBarTitle.foreground": v["fg"],
            "sideBarSectionHeader.background": v["bg_sidebar"],
            "sideBarSectionHeader.foreground": v["fg_muted"],
            "sideBarSectionHeader.border": v["border_subtle"],

            # Lists & Trees
            "list.activeSelectionBackground": v["bg_selection"],
            "list.activeSelectionForeground": v["fg"],
            "list.inactiveSelectionBackground": v["bg_active_line"],
            "list.inactiveSelectionForeground": v["fg"],
            "list.hoverBackground": v["bg_hover"],
            "list.hoverForeground": v["fg"],
            "list.focusOutline": v["border_focus"],
            "list.highlightForeground": v["fn"],
            "list.warningForeground": v["warn"],
            "list.errorForeground": v["err"],
            "tree.indentGuidesStroke": v["border"],

            # Editor Groups & Tabs
            "editorGroup.border": v["border"],
            "editorGroupHeader.tabsBackground": v["bg_titlebar"],
            "editorGroupHeader.tabsBorder": v["border"],
            "editorGroupHeader.noTabsBackground": v["bg_sidebar"],
            "tab.activeBackground": v["bg_editor"],
            "tab.activeForeground": v["fg"],
            "tab.activeBorderTop": v["fn"],
            "tab.activeBorder": v["bg_editor"],
            "tab.inactiveBackground": v["bg_titlebar"],
            "tab.inactiveForeground": v["fg_comment"],
            "tab.hoverBackground": v["bg_active_line"],
            "tab.hoverForeground": v["fg"],
            "tab.border": v["border_subtle"],
            "tab.unfocusedActiveBorderTop": v["fg_comment"],
            "tab.activeModifiedBorder": v["type"],
            "breadcrumb.background": v["bg_editor"],
            "breadcrumb.foreground": v["fg_muted"],
            "breadcrumb.focusForeground": v["fg"],
            "breadcrumb.activeSelectionForeground": v["fn"],

            # Editor Core
            "editor.background": v["bg_editor"],
            "editor.foreground": v["fg"],
            "editorLineNumber.foreground": v["fg_line_num"],
            "editorLineNumber.activeForeground": v["fg_line_num_active"],
            "editorCursor.foreground": v["fn"],
            "editorCursor.background": v["bg_editor"],
            "editor.lineHighlightBackground": v["bg_active_line"],
            "editor.lineHighlightBorder": "#00000000",
            "editor.selectionBackground": v["bg_selection"],
            "editor.inactiveSelectionBackground": v["bg_selection_inactive"],
            "editor.selectionHighlightBackground": with_alpha(v["fn"], "22"),
            "editor.wordHighlightBackground": with_alpha(v["fn"], "20"),
            "editor.wordHighlightStrongBackground": with_alpha(v["type"], "26"),
            "editor.findMatchBackground": v["bg_find"],
            "editor.findMatchBorder": with_alpha(v["type"], "99"),
            "editor.findMatchHighlightBackground": v["bg_find_match"],
            "editor.hoverHighlightBackground": with_alpha(v["fn"], "1C"),
            "editor.foldBackground": with_alpha(v["fn"], "12"),
            "editorIndentGuide.background1": v["border_subtle"],
            "editorIndentGuide.activeBackground1": with_alpha(v["fn"], "55"),
            "editorRuler.foreground": v["border_subtle"],
            "editorWhitespace.foreground": with_alpha(v["fg_line_num"], "66"),
            "editorLink.activeForeground": v["fn"],

            # Inlay Hints & CodeLens (vital for Java/TS eye comfort!)
            "editorInlayHint.background": v["bg_inlay"],
            "editorInlayHint.foreground": v["fg_inlay"],
            "editorInlayHint.typeBackground": v["bg_inlay"],
            "editorInlayHint.typeForeground": with_alpha(v["type"], "A8"),
            "editorInlayHint.parameterBackground": v["bg_inlay"],
            "editorInlayHint.parameterForeground": v["fg_inlay"],
            "editorCodeLens.foreground": v["fg_comment"],
            "editorLightBulb.foreground": v["type"],

            # Bracket Pair Colorization (soft prism rainbow, low glare)
            "editorBracketMatch.background": with_alpha(v["fn"], "28"),
            "editorBracketMatch.border": with_alpha(v["fn"], "77"),
            "editorBracketHighlight.foreground1": v["fn"],
            "editorBracketHighlight.foreground2": v["kw"],
            "editorBracketHighlight.foreground3": v["prop"],
            "editorBracketHighlight.foreground4": v["type"],
            "editorBracketHighlight.foreground5": v["str"],
            "editorBracketHighlight.foreground6": v["anno"],
            "editorBracketHighlight.unexpectedBracket.foreground": v["err"],

            # Diagnostics
            "editorError.foreground": v["err"],
            "editorWarning.foreground": v["warn"],
            "editorInfo.foreground": v["info"],
            "editorHint.foreground": v["prop"],
            "editorGutter.background": v["bg_editor"],
            "editorGutter.addedBackground": v["git_add"],
            "editorGutter.modifiedBackground": v["git_mod"],
            "editorGutter.deletedBackground": v["git_del"],

            # Diff Editor
            "diffEditor.insertedTextBackground": with_alpha(v["git_add"], "20"),
            "diffEditor.insertedLineBackground": with_alpha(v["git_add"], "14"),
            "diffEditor.removedTextBackground": with_alpha(v["git_del"], "24"),
            "diffEditor.removedLineBackground": with_alpha(v["git_del"], "16"),
            "diffEditor.diagonalFill": v["border"],

            # Widgets, Hover, Autocomplete, Peek
            "editorWidget.background": v["bg_elevated"],
            "editorWidget.foreground": v["fg"],
            "editorWidget.border": v["border"],
            "editorSuggestWidget.background": v["bg_elevated"],
            "editorSuggestWidget.border": v["border"],
            "editorSuggestWidget.foreground": v["fg"],
            "editorSuggestWidget.highlightForeground": v["fn"],
            "editorSuggestWidget.selectedBackground": v["bg_selection"],
            "editorHoverWidget.background": v["bg_elevated"],
            "editorHoverWidget.border": v["border"],
            "peekView.border": v["border_focus"],
            "peekViewEditor.background": v["bg_sidebar"],
            "peekViewResult.background": v["bg_titlebar"],
            "peekViewTitle.background": v["bg_elevated"],

            # Inputs, Buttons, Badges, QuickInput
            "input.background": v["bg_input"],
            "input.foreground": v["fg"],
            "input.border": v["border"],
            "input.placeholderForeground": v["fg_comment"],
            "inputOption.activeBorder": v["fn"],
            "inputOption.activeBackground": with_alpha(v["fn"], "28"),
            "dropdown.background": v["bg_input"],
            "dropdown.foreground": v["fg"],
            "dropdown.border": v["border"],
            "button.background": v["fn"],
            "button.foreground": v["bg_titlebar"],
            "button.hoverBackground": a["brightBlue"],
            "button.secondaryBackground": v["bg_hover"],
            "button.secondaryForeground": v["fg"],
            "badge.background": with_alpha(v["fn"], "2E"),
            "badge.foreground": v["fn"],
            "quickInput.background": v["bg_elevated"],
            "quickInput.foreground": v["fg"],
            "quickInputList.focusBackground": v["bg_selection"],
            "commandCenter.background": v["bg_input"],
            "commandCenter.border": v["border"],
            "commandCenter.foreground": v["fg_dim"],

            # Panel & Integrated Terminal
            "panel.background": v["bg_panel"],
            "panel.border": v["border"],
            "panelTitle.activeBorder": v["fn"],
            "panelTitle.activeForeground": v["fg"],
            "panelTitle.inactiveForeground": v["fg_comment"],
            "terminal.background": v["bg_panel"],
            "terminal.foreground": v["fg"],
            "terminalCursor.foreground": v["fn"],
            "terminal.selectionBackground": v["bg_selection"],
            "terminal.ansiBlack": a["black"],
            "terminal.ansiRed": a["red"],
            "terminal.ansiGreen": a["green"],
            "terminal.ansiYellow": a["yellow"],
            "terminal.ansiBlue": a["blue"],
            "terminal.ansiMagenta": a["magenta"],
            "terminal.ansiCyan": a["cyan"],
            "terminal.ansiWhite": a["white"],
            "terminal.ansiBrightBlack": a["brightBlack"],
            "terminal.ansiBrightRed": a["brightRed"],
            "terminal.ansiBrightGreen": a["brightGreen"],
            "terminal.ansiBrightYellow": a["brightYellow"],
            "terminal.ansiBrightBlue": a["brightBlue"],
            "terminal.ansiBrightMagenta": a["brightMagenta"],
            "terminal.ansiBrightCyan": a["brightCyan"],
            "terminal.ansiBrightWhite": a["brightWhite"],

            # Status Bar
            "statusBar.background": v["bg_sidebar"],
            "statusBar.foreground": v["fg_muted"],
            "statusBar.border": v["border"],
            "statusBar.noFolderBackground": v["bg_sidebar"],
            "statusBar.debuggingBackground": "#2A2135",
            "statusBar.debuggingForeground": v["kw"],
            "statusBarItem.hoverBackground": v["bg_hover"],
            "statusBarItem.remoteBackground": with_alpha(v["kw"], "28"),
            "statusBarItem.remoteForeground": v["kw"],

            # Git Decorations
            "gitDecoration.addedResourceForeground": v["git_add"],
            "gitDecoration.modifiedResourceForeground": v["git_mod"],
            "gitDecoration.deletedResourceForeground": v["git_del"],
            "gitDecoration.untrackedResourceForeground": v["git_add"],
            "gitDecoration.ignoredResourceForeground": v["fg_line_num"],
            "gitDecoration.conflictingResourceForeground": v["anno"],

            # Scrollbar & Minimap & Notifications
            "scrollbar.shadow": "#00000033",
            "scrollbarSlider.background": with_alpha(v["fg_comment"], "2E"),
            "scrollbarSlider.hoverBackground": with_alpha(v["fg_comment"], "4D"),
            "scrollbarSlider.activeBackground": with_alpha(v["fn"], "55"),
            "minimap.background": v["bg_editor"],
            "minimap.selectionHighlight": with_alpha(v["fn"], "44"),
            "notifications.background": v["bg_elevated"],
            "notifications.foreground": v["fg"],
            "notifications.border": v["border"],
            "progressBar.background": v["fn"],
        },
        "semanticTokenColors": {
            # Universal + Java / Python / TypeScript semantic tokens
            "namespace": v["fg_dim"],
            "package": v["fg_dim"],
            "module": v["fg_dim"],
            "class": v["type"],
            "interface": v["type"],
            "struct": v["type"],
            "enum": v["type"],
            "record": v["type"],
            "type": v["type"],
            "typeParameter": v["prop"],
            "function": v["fn"],
            "method": v["fn"],
            "method.static": {"foreground": v["fn"], "fontStyle": "italic"},
            "function.defaultLibrary": v["prop"],
            "macro": v["anno"],
            "decorator": v["anno"],
            "annotation": v["anno"],
            "annotationMember": v["prop"],
            "property": v["prop"],
            "property.readonly": v["prop"],
            "property.static": {"foreground": v["prop"], "fontStyle": "italic"},
            "enumMember": v["prop"],
            "variable": v["fg"],
            "variable.readonly": v["prop"],
            "variable.defaultLibrary": v["prop"],
            "parameter": v["fg"],
            "keyword": v["kw"],
            "modifier": v["kw"],
            "string": v["str"],
            "number": v["anno"],
            "regexp": v["prop"],
            "operator": v["fg_muted"],
            "comment": {"foreground": v["fg_comment"], "fontStyle": "italic"},
        },
        "tokenColors": [
            {
                "name": "Comments & Javadoc",
                "scope": [
                    "comment",
                    "punctuation.definition.comment",
                    "comment.block.javadoc",
                ],
                "settings": {"foreground": v["fg_comment"], "fontStyle": "italic"},
            },
            {
                "name": "Javadoc & Docstring Tags",
                "scope": [
                    "keyword.other.documentation.javadoc",
                    "storage.type.class.jsdoc",
                    "punctuation.definition.block.tag.jsdoc",
                ],
                "settings": {"foreground": v["prop"], "fontStyle": "italic"},
            },
            {
                "name": "Javadoc Param Names",
                "scope": [
                    "variable.parameter.javadoc",
                    "variable.other.jsdoc",
                ],
                "settings": {"foreground": v["fg_dim"], "fontStyle": "italic"},
            },
            {
                "name": "Keywords & Storage Modifiers",
                "scope": [
                    "keyword",
                    "keyword.control",
                    "keyword.other.package",
                    "keyword.other.import",
                    "storage.type",
                    "storage.modifier",
                    "storage.type.primitive.java",
                    "storage.type.local-variable.java",
                ],
                "settings": {"foreground": v["kw"]},
            },
            {
                "name": "Operators & Punctuation (Noise Reduction)",
                "scope": [
                    "punctuation",
                    "punctuation.separator",
                    "punctuation.terminator",
                    "punctuation.accessor",
                    "punctuation.bracket",
                    "punctuation.definition.parameters",
                    "punctuation.definition.block",
                    "punctuation.section",
                    "meta.brace",
                    "keyword.operator",
                    "keyword.operator.assignment",
                    "keyword.operator.arithmetic",
                    "keyword.operator.comparison",
                    "keyword.operator.logical",
                    "keyword.operator.arrow",
                ],
                "settings": {"foreground": v["fg_muted"]},
            },
            {
                "name": "Logical & Word Operators (new, instanceof, in, and, or)",
                "scope": [
                    "keyword.operator.new",
                    "keyword.operator.expression",
                    "keyword.operator.logical.python",
                    "keyword.operator.instanceof",
                ],
                "settings": {"foreground": v["kw"]},
            },
            {
                "name": "Functions & Methods",
                "scope": [
                    "entity.name.function",
                    "meta.function-call entity.name.function",
                    "meta.method-call entity.name.function",
                    "support.function",
                    "variable.function",
                ],
                "settings": {"foreground": v["fn"]},
            },
            {
                "name": "Classes, Interfaces, Types & Generics",
                "scope": [
                    "entity.name.type",
                    "entity.name.class",
                    "entity.other.inherited-class",
                    "support.class",
                    "support.type",
                    "storage.type.java",
                    "storage.type.generic.java",
                    "storage.type.object.array.java",
                ],
                "settings": {"foreground": v["type"]},
            },
            {
                "name": "Annotations, Decorators & JSX/HTML Tags",
                "scope": [
                    "storage.type.annotation",
                    "punctuation.definition.annotation",
                    "entity.name.function.decorator",
                    "meta.decorator",
                    "punctuation.definition.decorator",
                    "entity.name.tag",
                ],
                "settings": {"foreground": v["anno"]},
            },
            {
                "name": "Numbers & Language Constants",
                "scope": [
                    "constant.numeric",
                    "constant.language",
                    "constant.language.boolean",
                    "constant.language.null",
                ],
                "settings": {"foreground": v["anno"]},
            },
            {
                "name": "Strings & Template Literals",
                "scope": [
                    "string",
                    "string.quoted",
                    "string.template",
                    "punctuation.definition.string",
                ],
                "settings": {"foreground": v["str"]},
            },
            {
                "name": "String Escapes & Regex",
                "scope": [
                    "constant.character.escape",
                    "string.regexp",
                    "punctuation.section.embedded",
                    "punctuation.definition.template-expression",
                ],
                "settings": {"foreground": v["prop"]},
            },
            {
                "name": "Properties, Fields, Constants, Attributes",
                "scope": [
                    "variable.other.property",
                    "variable.other.object.property",
                    "variable.other.constant",
                    "variable.other.enummember",
                    "entity.other.attribute-name",
                    "support.type.property-name.json",
                    "entity.name.tag.yaml",
                    "variable.parameter.function-call.python",
                ],
                "settings": {"foreground": v["prop"]},
            },
            {
                "name": "Variables & Parameters",
                "scope": [
                    "variable",
                    "variable.other",
                    "variable.parameter",
                    "meta.definition.variable",
                ],
                "settings": {"foreground": v["fg"]},
            },
            {
                "name": "this / self / super",
                "scope": [
                    "variable.language.this",
                    "variable.language.super",
                    "variable.parameter.function.language.special.self.python",
                    "variable.language.special.self.python",
                ],
                "settings": {"foreground": v["kw"], "fontStyle": "italic"},
            },
            {
                "name": "Markdown Headings",
                "scope": ["markup.heading", "entity.name.section.markdown"],
                "settings": {"foreground": v["fn"], "fontStyle": "bold"},
            },
            {
                "name": "Markdown Bold & Italic",
                "scope": ["markup.bold"],
                "settings": {"foreground": v["type"], "fontStyle": "bold"},
            },
            {
                "name": "Markdown Italic",
                "scope": ["markup.italic"],
                "settings": {"foreground": v["kw"], "fontStyle": "italic"},
            },
            {
                "name": "Markdown Inline Code",
                "scope": ["markup.inline.raw", "markup.fenced_code.block"],
                "settings": {"foreground": v["str"]},
            },
            {
                "name": "Markdown Links",
                "scope": ["markup.underline.link"],
                "settings": {"foreground": v["prop"]},
            },
            {
                "name": "Invalid / Illegal",
                "scope": ["invalid", "invalid.illegal"],
                "settings": {"foreground": v["err"]},
            },
        ],
    }


def write_vscode_extension() -> Path:
    themes_dir = VSCODE_DIR / "themes"
    themes_dir.mkdir(parents=True, exist_ok=True)

    contributes_themes = []
    for key, v in VARIANTS.items():
        theme_filename = f"{v['id']}.json"
        theme_obj = build_vscode_theme(v)
        (themes_dir / theme_filename).write_text(
            json.dumps(theme_obj, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        contributes_themes.append(
            {
                "id": v["label"],
                "label": v["label"],
                "uiTheme": "vs-dark",
                "path": f"./themes/{theme_filename}",
            }
        )

    pkg = {
        "name": "antigravity-prism",
        "displayName": "Antigravity Prism",
        "description": "Eye-friendly obsidian dark theme family inspired by the Antigravity terminal palette — engineered to reduce halation and visual fatigue for Java, Python, TypeScript, and long reading sessions.",
        "version": VERSION,
        "publisher": PUBLISHER,
        "license": "MIT",
        "icon": "icon.png",
        "homepage": "https://github.com/kelinkelin/antigravity-prism-theme#readme",
        "repository": {
            "type": "git",
            "url": "https://github.com/kelinkelin/antigravity-prism-theme.git",
        },
        "engines": {"vscode": "^1.75.0"},
        "categories": ["Themes"],
        "keywords": ["theme", "dark", "eye-care", "java", "obsidian", "prism", "anti-halation"],
        "contributes": {"themes": contributes_themes},
    }
    (VSCODE_DIR / "package.json").write_text(
        json.dumps(pkg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (VSCODE_DIR / "LICENSE").write_text(
        "MIT License\n\nCopyright (c) 2026 Antigravity Prism\n\n"
        "Permission is hereby granted, free of charge, to any person obtaining a copy "
        "of this software to use, copy, modify, and distribute without restriction.\n",
        encoding="utf-8",
    )
    (VSCODE_DIR / "README.md").write_text(
        "# Antigravity Prism Theme for VS Code\n\n"
        "An eye-friendly dark theme family inspired by the Antigravity terminal palette.\n\n"
        "## Variants Included\n"
        "- **Antigravity Prism Obsidian** (`#121318`) — Balanced daily anti-halation slate (recommended)\n"
        "- **Antigravity Prism Deep** (`#0E0F13`) — Low-glare OLED dark closest to the native terminal\n"
        "- **Antigravity Prism Mist** (`#181A22`) — Soft lifted slate for marathon code reading\n\n"
        "## Install\n"
        "Run `code --install-extension antigravity-prism-vscode-1.0.0.vsix` or choose "
        "**Extensions → ... → Install from VSIX...** in VS Code.\n",
        encoding="utf-8",
    )
    generate_prism_png(VSCODE_DIR / "icon.png", size=128)

    # Package OPC-compliant .vsix
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    vsix_path = DIST_DIR / f"antigravity-prism-vscode-{VERSION}.vsix"

    content_types_xml = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension=".json" ContentType="application/json"/>
  <Default Extension=".md" ContentType="text/markdown"/>
  <Default Extension=".png" ContentType="image/png"/>
  <Default Extension=".vsixmanifest" ContentType="text/xml"/>
  <Default Extension=".txt" ContentType="text/plain"/>
</Types>
"""
    manifest_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011" xmlns:d="http://schemas.microsoft.com/developer/vsx-schema-design/2011">
  <Metadata>
    <Identity Language="en-US" Id="antigravity-prism" Version="{VERSION}" Publisher="{PUBLISHER}"/>
    <DisplayName>Antigravity Prism</DisplayName>
    <Description xml:space="preserve">Eye-friendly obsidian dark theme family inspired by the Antigravity terminal palette — engineered to reduce halation and visual fatigue for Java, Python, TypeScript, and long reading sessions.</Description>
    <Tags>theme,dark,eye-care,java,obsidian,prism</Tags>
    <Categories>Themes</Categories>
    <GalleryFlags>Public</GalleryFlags>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.75.0"/>
      <Property Id="Microsoft.VisualStudio.Code.ExtensionDependencies" Value=""/>
      <Property Id="Microsoft.VisualStudio.Code.ExtensionPack" Value=""/>
      <Property Id="Microsoft.VisualStudio.Code.ExtensionKind" Value="ui"/>
      <Property Id="Microsoft.VisualStudio.Services.Branding.Color" Value="#121318"/>
      <Property Id="Microsoft.VisualStudio.Services.Branding.Theme" Value="dark"/>
    </Properties>
    <Icon>extension/icon.png</Icon>
  </Metadata>
  <Installation>
    <InstallationTarget Id="Microsoft.VisualStudio.Code"/>
  </Installation>
  <Dependencies/>
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.Details" Path="extension/README.md" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Icons.Default" Path="extension/icon.png" Addressable="true"/>
  </Assets>
</PackageManifest>
"""
    with zipfile.ZipFile(vsix_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("extension.vsixmanifest", manifest_xml)
        for file_path in sorted(VSCODE_DIR.rglob("*")):
            if file_path.is_file():
                arcname = f"extension/{file_path.relative_to(VSCODE_DIR).as_posix()}"
                zf.write(file_path, arcname)

    return vsix_path


# ---------------------------------------------------------------------------
# 2. IntelliJ IDEA Theme Plugin Builder (.theme.json + .xml/.icls + .jar)
# ---------------------------------------------------------------------------

def build_idea_ui_theme(v: dict) -> dict:
    return {
        "name": v["label"],
        "dark": True,
        "author": "Antigravity Prism",
        "editorScheme": f"/themes/{v['id']}.xml",
        "colors": {
            "bgEditor": v["bg_editor"],
            "bgSidebar": v["bg_sidebar"],
            "bgHeader": v["bg_titlebar"],
            "bgElevated": v["bg_elevated"],
            "bgInput": v["bg_input"],
            "bgActive": v["bg_active_line"],
            "bgHover": v["bg_hover"],
            "bgSelection": v["bg_selection"],
            "bgSelectionInactive": v["bg_selection_inactive"],
            "border": v["border"],
            "borderSubtle": v["border_subtle"],
            "borderFocus": v["border_focus"],
            "fg": v["fg"],
            "fgDim": v["fg_dim"],
            "fgMuted": v["fg_muted"],
            "fgComment": v["fg_comment"],
            "accent": v["fn"],
            "lavender": v["kw"],
            "green": v["str"],
            "amber": v["type"],
            "coral": v["anno"],
            "cyan": v["prop"],
            "error": v["err"],
        },
        "ui": {
            "*": {
                "background": "bgSidebar",
                "foreground": "fg",
                "infoForeground": "fgMuted",
                "disabledForeground": "fgComment",
                "inactiveBackground": "bgHeader",
                "disabledBackground": "bgHeader",
                "selectionBackground": "bgSelection",
                "selectionForeground": "fg",
                "selectionInactiveBackground": "bgSelectionInactive",
                "selectionInactiveForeground": "fgDim",
                "lightSelectionBackground": "bgActive",
                "lightSelectionForeground": "fg",
                "hoverBackground": "bgHover",
                "pressedBackground": "bgSelection",
                "borderColor": "border",
                "disabledBorderColor": "borderSubtle",
                "separatorColor": "border",
                "focusColor": "borderFocus",
                "focusedBorderColor": "borderFocus",
                "acceleratorForeground": "fgMuted",
                "acceleratorSelectionForeground": "fg",
                "errorForeground": "error",
                "modifiedItemForeground": "amber",
            },
            "ActionButton": {
                "hoverBackground": "bgHover",
                "hoverBorderColor": "bgHover",
                "pressedBackground": "bgSelection",
                "pressedBorderColor": "borderFocus",
            },
            "Button": {
                "startBackground": "bgElevated",
                "endBackground": "bgElevated",
                "startBorderColor": "border",
                "endBorderColor": "border",
                "foreground": "fg",
                "default.startBackground": "accent",
                "default.endBackground": "accent",
                "default.startBorderColor": "accent",
                "default.endBorderColor": "accent",
                "default.foreground": "bgHeader",
                "default.focusedBorderColor": "borderFocus",
                "focusedBorderColor": "borderFocus",
            },
            "Borders": {
                "color": "border",
                "ContrastBorderColor": "border",
            },
            "ComboBox": {
                "background": "bgInput",
                "nonEditableBackground": "bgInput",
                "ArrowButton.background": "bgInput",
                "ArrowButton.nonEditableBackground": "bgInput",
                "selectionBackground": "bgSelection",
            },
            "CompletionPopup": {
                "background": "bgElevated",
                "selectionBackground": "bgSelection",
                "selectionInactiveBackground": "bgActive",
                "matchForeground": "accent",
                "foreground": "fg",
            },
            "Component": {
                "borderColor": "border",
                "focusedBorderColor": "borderFocus",
                "focusColor": "borderFocus",
                "errorFocusColor": "error",
                "warningFocusColor": "amber",
                "infoForeground": "fgMuted",
            },
            "DefaultTabs": {
                "background": "bgHeader",
                "hoverBackground": "bgActive",
                "underlineColor": "accent",
                "inactiveUnderlineColor": "fgComment",
                "underlinedTabBackground": "bgEditor",
                "underlinedTabForeground": "fg",
                "underlineHeight": 2,
                "borderColor": "border",
            },
            "Editor": {
                "background": "bgEditor",
                "foreground": "fg",
                "shortcutForeground": "accent",
            },
            "EditorPane": {
                "background": "bgEditor",
                "inactiveBackground": "bgEditor",
            },
            "EditorTabs": {
                "background": "bgHeader",
                "borderColor": "border",
                "hoverBackground": "bgActive",
                "inactiveColoredFileBackground": "bgHeader",
                "underlinedTabBackground": "bgEditor",
                "underlinedTabForeground": "fg",
                "underlineColor": "accent",
                "inactiveUnderlineColor": "fgComment",
                "underlineHeight": 2,
            },
            "FileColor": {
                "Yellow": "#252118",
                "Green": "#18241C",
                "Blue": "#18202D",
                "Violet": "#211C2D",
                "Orange": "#281E19",
                "Rose": "#2A1B20",
            },
            "Link": {
                "activeForeground": "accent",
                "hoverForeground": "accent",
                "pressedForeground": "lavender",
                "visitedForeground": "lavender",
            },
            "List": {
                "background": "bgSidebar",
                "selectionBackground": "bgSelection",
                "selectionInactiveBackground": "bgActive",
                "hoverBackground": "bgHover",
                "hoverInactiveBackground": "bgActive",
            },
            "MainToolbar": {
                "background": "bgHeader",
                "inactiveBackground": "bgHeader",
                "Dropdown.hoverBackground": "bgHover",
                "Dropdown.pressedBackground": "bgSelection",
                "Icon.hoverBackground": "bgHover",
                "Icon.pressedBackground": "bgSelection",
            },
            "MainWindow": {
                "Tab.selectedBackground": "bgEditor",
                "Tab.selectedForeground": "fg",
                "Tab.hoverBackground": "bgActive",
                "Tab.borderColor": "border",
            },
            "Menu": {
                "background": "bgElevated",
                "borderColor": "border",
                "selectionBackground": "bgSelection",
                "selectionForeground": "fg",
            },
            "MenuBar": {
                "background": "bgHeader",
                "borderColor": "border",
            },
            "NavBar": {
                "borderColor": "border",
            },
            "Notification": {
                "background": "bgElevated",
                "borderColor": "border",
                "errorBackground": "#2A1B20",
                "errorBorderColor": "error",
                "ToolWindow.informativeBackground": "bgElevated",
                "ToolWindow.warningBackground": "#272116",
                "ToolWindow.errorBackground": "#2A1B20",
            },
            "Panel": {
                "background": "bgSidebar",
                "foreground": "fg",
            },
            "Plugins": {
                "background": "bgSidebar",
                "lightSelectionBackground": "bgActive",
                "Button.installBackground": "accent",
                "Button.installForeground": "bgHeader",
                "Button.installBorderColor": "accent",
                "tagBackground": "bgElevated",
                "tagForeground": "fgDim",
            },
            "Popup": {
                "background": "bgElevated",
                "borderColor": "border",
                "inactiveBorderColor": "borderSubtle",
                "Header.activeBackground": "bgHeader",
                "Header.inactiveBackground": "bgHeader",
                "Advertiser.background": "bgHeader",
                "Advertiser.borderColor": "border",
                "Toolbar.background": "bgHeader",
                "Toolbar.borderColor": "border",
            },
            "PopupMenu": {
                "background": "bgElevated",
                "borderColor": "border",
                "selectionBackground": "bgSelection",
            },
            "ProgressBar": {
                "progressColor": "accent",
                "indeterminateStartColor": "accent",
                "indeterminateEndColor": "lavender",
                "trackColor": "bgActive",
                "passedColor": "green",
                "failedColor": "error",
            },
            "ScrollBar": {
                "Transparent.thumbColor": with_alpha(v["fg_comment"], "40"),
                "Transparent.thumbBorderColor": with_alpha(v["fg_comment"], "20"),
                "Transparent.hoverThumbColor": with_alpha(v["fg_comment"], "68"),
                "Transparent.hoverThumbBorderColor": with_alpha(v["fg_comment"], "40"),
                "Mac.Transparent.thumbColor": with_alpha(v["fg_comment"], "40"),
                "Mac.Transparent.thumbBorderColor": with_alpha(v["fg_comment"], "20"),
                "Mac.Transparent.hoverThumbColor": with_alpha(v["fg_comment"], "68"),
                "Mac.Transparent.hoverThumbBorderColor": with_alpha(v["fg_comment"], "40"),
            },
            "SearchEverywhere": {
                "Header.background": "bgHeader",
                "SearchField.background": "bgInput",
                "SearchField.borderColor": "border",
                "Tab.selectedBackground": "bgSelection",
                "Tab.selectedForeground": "fg",
            },
            "SideStripe": {
                "background": "bgHeader",
            },
            "StatusBar": {
                "background": "bgHeader",
                "borderColor": "border",
                "hoverBackground": "bgHover",
                "Widget.hoverBackground": "bgHover",
            },
            "TabbedPane": {
                "background": "bgSidebar",
                "hoverColor": "bgHover",
                "underlineColor": "accent",
                "focusColor": "bgSelection",
                "contentAreaColor": "border",
            },
            "Table": {
                "background": "bgSidebar",
                "stripeColor": "bgActive",
                "selectionBackground": "bgSelection",
                "selectionInactiveBackground": "bgActive",
                "hoverBackground": "bgHover",
                "gridColor": "borderSubtle",
            },
            "TextArea": {
                "background": "bgInput",
                "selectionBackground": "bgSelection",
            },
            "TextField": {
                "background": "bgInput",
                "selectionBackground": "bgSelection",
            },
            "TitlePane": {
                "background": "bgHeader",
                "inactiveBackground": "bgHeader",
                "infoForeground": "fgMuted",
            },
            "ToolTip": {
                "background": "bgElevated",
                "borderColor": "border",
                "foreground": "fg",
                "infoForeground": "fgMuted",
            },
            "ToolWindow": {
                "background": "bgSidebar",
                "Header.background": "bgHeader",
                "Header.inactiveBackground": "bgHeader",
                "Header.borderColor": "border",
                "HeaderTab.selectedBackground": "bgActive",
                "HeaderTab.selectedInactiveBackground": "bgSidebar",
                "HeaderTab.hoverBackground": "bgHover",
                "HeaderTab.underlineColor": "accent",
                "HeaderTab.inactiveUnderlineColor": "fgComment",
                "HeaderTab.underlineHeight": 2,
                "Button.hoverBackground": "bgHover",
                "Button.selectedBackground": "bgSelection",
                "Button.selectedForeground": "fg",
                "Stripe.background": "bgHeader",
                "Stripe.borderColor": "border",
            },
            "Tree": {
                "background": "bgSidebar",
                "selectionBackground": "bgSelection",
                "selectionInactiveBackground": "bgActive",
                "hoverBackground": "bgHover",
                "hoverInactiveBackground": "bgActive",
                "hash": "border",
                "modifiedItemForeground": "amber",
                "rowHeight": 24,
            },
            "VersionControl": {
                "Log.Commit.currentBranchBackground": "bgActive",
                "Log.Commit.hoveredBackground": "bgHover",
                "FileHistory.Commit.selectedBranchBackground": "bgActive",
                "RefLabel.backgroundBase": "bgElevated",
                "RefLabel.foreground": "fg",
            },
            "WelcomeScreen": {
                "background": "bgEditor",
                "SidePanel.background": "bgSidebar",
                "separatorColor": "border",
                "Projects.selectionBackground": "bgSelection",
                "Projects.selectionInactiveBackground": "bgActive",
            },
        },
        "icons": {
            "ColorPalette": {
                "Actions.Grey": v["fg_muted"],
                "Actions.Red": v["err"],
                "Actions.Yellow": v["type"],
                "Actions.Green": v["str"],
                "Actions.Blue": v["fn"],
                "Actions.GreyInline": v["fg_comment"],
                "Objects.Grey": v["fg_muted"],
                "Objects.RedStatus": v["err"],
                "Objects.Red": v["anno"],
                "Objects.Pink": v["kw"],
                "Objects.Yellow": v["type"],
                "Objects.Green": v["str"],
                "Objects.Blue": v["fn"],
                "Objects.Purple": v["kw"],
                "Objects.BlackText": v["bg_titlebar"],
                "Checkbox.Background.Default.Dark": v["bg_input"],
                "Checkbox.Border.Default.Dark": v["border"],
                "Checkbox.Foreground.Selected.Dark": v["bg_titlebar"],
                "Checkbox.Background.Selected.Dark": v["fn"],
                "Checkbox.Border.Selected.Dark": v["fn"],
                "Checkbox.Focus.Thin.Default.Dark": v["border_focus"],
                "Checkbox.Focus.Thin.Selected.Dark": v["border_focus"],
            }
        },
    }


def build_idea_editor_scheme_xml(v: dict) -> str:
    """Build a JetBrains Editor Color Scheme XML (works both embedded in plugin and as .icls)."""
    h = strip_hash
    a = v["ansi"]

    scheme = ET.Element(
        "scheme",
        {
            "name": v["label"],
            "version": "142",
            "parent_scheme": "Darcula",
        },
    )

    meta = ET.SubElement(scheme, "metaInfo")
    ET.SubElement(meta, "property", {"name": "ide"}).text = "idea"
    ET.SubElement(meta, "property", {"name": "originalScheme"}).text = v["label"]

    # Editor / Gutter / Scrollbar / VCS colors
    colors_el = ET.SubElement(scheme, "colors")
    color_map = {
        "ADDED_LINES_COLOR": h(v["git_add"]),
        "ANNOTATIONS_COLOR": h(v["fg_muted"]),
        "CARET_COLOR": h(v["fn"]),
        "CARET_ROW_COLOR": h(v["bg_active_line"]),
        "CONSOLE_BACKGROUND_KEY": h(v["bg_panel"]),
        "DELETED_LINES_COLOR": h(v["git_del"]),
        "DIFF_SEPARATORS_BACKGROUND": h(v["bg_sidebar"]),
        "DOCUMENTATION_COLOR": h(v["bg_elevated"]),
        "EDITOR_TEARLINE_COLOR": h(v["border"]),
        "ERROR_HINT": h(v["diff_del_bg"]),
        "FILESTATUS_ADDED": h(v["git_add"]),
        "FILESTATUS_DELETED": h(v["git_del"]),
        "FILESTATUS_IDEA_FILESTATUS_IGNORED": h(v["fg_line_num"]),
        "FILESTATUS_MODIFIED": h(v["git_mod"]),
        "FILESTATUS_NOT_CHANGED_IMMEDIATE": h(v["fn"]),
        "FILESTATUS_UNKNOWN": h(v["git_add"]),
        "GUTTER_BACKGROUND": h(v["bg_editor"]),
        "INDENT_GUIDE": h(v["border_subtle"]),
        "INFORMATION_HINT": h(v["bg_elevated"]),
        "LINE_NUMBERS_COLOR": h(v["fg_line_num"]),
        "LINE_NUMBER_ON_CARET_ROW_COLOR": h(v["fg_line_num_active"]),
        "LOOKUP_COLOR": h(v["bg_elevated"]),
        "MATCHED_BRACES_INDENT_GUIDE_COLOR": h(v["border_focus"]),
        "METHOD_SEPARATORS_COLOR": h(v["border_subtle"]),
        "MODIFIED_LINES_COLOR": h(v["git_mod"]),
        "NOTIFICATION_BACKGROUND": h(v["bg_elevated"]),
        "READONLY_BACKGROUND": h(v["bg_sidebar"]),
        "RIGHT_MARGIN_COLOR": h(v["border_subtle"]),
        "SELECTED_INDENT_GUIDE": h(v["border_focus"]),
        "SELECTED_TEARLINE_COLOR": h(v["border_focus"]),
        "SELECTION_BACKGROUND": h(v["bg_selection"]),
        "SELECTION_FOREGROUND": "",
        "SOFT_WRAP_SIGN_COLOR": h(v["fg_comment"]),
        "TEARLINE_COLOR": h(v["border"]),
        "VISUAL_INDENT_GUIDE": h(v["border_subtle"]),
        "WHITESPACES": h(v["fg_line_num"]),
        "WHITESPACES_MODIFIED_LINES_COLOR": h(v["fg_comment"]),
    }
    for k, val in sorted(color_map.items()):
        ET.SubElement(colors_el, "option", {"name": k, "value": val})

    # Syntax & Semantic Attributes
    attrs_el = ET.SubElement(scheme, "attributes")

    def add_attr(
        name: str,
        fg: str | None = None,
        bg: str | None = None,
        font_type: int | None = None,
        effect_color: str | None = None,
        effect_type: int | None = None,
        error_stripe: str | None = None,
    ) -> None:
        opt = ET.SubElement(attrs_el, "option", {"name": name})
        val = ET.SubElement(opt, "value")
        if fg is not None:
            ET.SubElement(val, "option", {"name": "FOREGROUND", "value": h(fg)})
        if bg is not None:
            ET.SubElement(val, "option", {"name": "BACKGROUND", "value": h(bg)})
        if font_type is not None:
            ET.SubElement(val, "option", {"name": "FONT_TYPE", "value": str(font_type)})
        if effect_color is not None:
            ET.SubElement(val, "option", {"name": "EFFECT_COLOR", "value": h(effect_color)})
        if error_stripe is not None:
            ET.SubElement(val, "option", {"name": "ERROR_STRIPE_COLOR", "value": h(error_stripe)})
        if effect_type is not None:
            ET.SubElement(val, "option", {"name": "EFFECT_TYPE", "value": str(effect_type)})

    # Core text & highlights
    add_attr("TEXT", fg=v["fg"], bg=v["bg_editor"])
    add_attr("FOLDED_TEXT_ATTRIBUTES", fg=v["fg_muted"], bg=v["bg_active_line"])
    add_attr("MATCHED_BRACE_ATTRIBUTES", fg=v["fg"], bg=v["bg_selection"], font_type=1)
    add_attr("UNMATCHED_BRACE_ATTRIBUTES", fg=v["err"], bg=v["diff_del_bg"])
    add_attr("IDENTIFIER_UNDER_CARET_ATTRIBUTES", bg=v["bg_selection_inactive"], error_stripe=v["fn"])
    add_attr("WRITE_IDENTIFIER_UNDER_CARET_ATTRIBUTES", bg=v["diff_mod_bg"], error_stripe=v["type"])
    add_attr("SEARCH_RESULT_ATTRIBUTES", bg=v["bg_find_match"], error_stripe=v["fn"])
    add_attr("WRITE_SEARCH_RESULT_ATTRIBUTES", bg=v["bg_find"], error_stripe=v["type"])
    add_attr("TEXT_SEARCH_RESULT_ATTRIBUTES", bg=v["bg_find"], effect_color=v["type"], effect_type=1, error_stripe=v["type"])
    add_attr("HYPERLINK_ATTRIBUTES", fg=v["fn"], effect_color=v["fn"], effect_type=1)
    add_attr("FOLLOWED_HYPERLINK_ATTRIBUTES", fg=v["kw"], effect_color=v["kw"], effect_type=1)
    add_attr("TODO_DEFAULT_ATTRIBUTES", fg=v["type"], font_type=2, error_stripe=v["type"])

    # Diagnostics & Inlay Hints (calm, non-distracting)
    add_attr("ERRORS_ATTRIBUTES", effect_color=v["err"], effect_type=2, error_stripe=v["err"])
    add_attr("WRONG_REFERENCES_ATTRIBUTES", fg=v["err"], error_stripe=v["err"])
    add_attr("WARNING_ATTRIBUTES", effect_color=v["warn"], effect_type=2, error_stripe=v["warn"])
    add_attr("WEAK_WARNING_ATTRIBUTES", effect_color=v["fg_comment"], effect_type=2)
    add_attr("NOT_USED_ELEMENT_ATTRIBUTES", fg=v["fg_comment"])
    add_attr("DEPRECATED_ATTRIBUTES", effect_color=v["fg_muted"], effect_type=3)
    add_attr("INLAY_DEFAULT", fg=v["fg_inlay"], bg=v["bg_inlay"])
    add_attr("INLAY_TEXT_WITHOUT_BACKGROUND", fg=v["fg_inlay"])
    add_attr("INLINE_PARAMETER_HINT", fg=v["fg_inlay"], bg=v["bg_inlay"])
    add_attr("INLINE_PARAMETER_HINT_CURRENT", fg=v["fg_dim"], bg=v["bg_selection_inactive"])
    add_attr("INLINE_PARAMETER_HINT_HIGHLIGHTED", fg=v["fg"], bg=v["bg_selection"])
    add_attr("CODE_LENS_BORDER_COLOR", effect_color=v["border"])

    # Defaults (inherited by all JetBrains languages)
    add_attr("DEFAULT_KEYWORD", fg=v["kw"])
    add_attr("DEFAULT_CLASS_NAME", fg=v["type"])
    add_attr("DEFAULT_INTERFACE_NAME", fg=v["type"])
    add_attr("DEFAULT_CLASS_REFERENCE", fg=v["type"])
    add_attr("DEFAULT_FUNCTION_DECLARATION", fg=v["fn"])
    add_attr("DEFAULT_FUNCTION_CALL", fg=v["fn"])
    add_attr("DEFAULT_STATIC_METHOD", fg=v["fn"], font_type=2)
    add_attr("DEFAULT_STRING", fg=v["str"])
    add_attr("DEFAULT_VALID_STRING_ESCAPE", fg=v["prop"])
    add_attr("DEFAULT_INVALID_STRING_ESCAPE", fg=v["err"], effect_color=v["err"], effect_type=2)
    add_attr("DEFAULT_NUMBER", fg=v["anno"])
    add_attr("DEFAULT_CONSTANT", fg=v["prop"])
    add_attr("DEFAULT_INSTANCE_FIELD", fg=v["prop"])
    add_attr("DEFAULT_STATIC_FIELD", fg=v["prop"], font_type=2)
    add_attr("DEFAULT_INSTANCE_METHOD", fg=v["fn"])
    add_attr("DEFAULT_IDENTIFIER", fg=v["fg"])
    add_attr("DEFAULT_LOCAL_VARIABLE", fg=v["fg"])
    add_attr("DEFAULT_PARAMETER", fg=v["fg"])
    add_attr("DEFAULT_REASSIGNED_LOCAL_VARIABLE", fg=v["fg"], effect_color=v["fg_comment"], effect_type=1)
    add_attr("DEFAULT_REASSIGNED_PARAMETER", fg=v["fg"], effect_color=v["fg_comment"], effect_type=1)
    add_attr("DEFAULT_METADATA", fg=v["anno"])
    add_attr("DEFAULT_LABEL", fg=v["prop"])
    add_attr("DEFAULT_TAG", fg=v["anno"])
    add_attr("DEFAULT_ATTRIBUTE", fg=v["prop"])

    # Punctuation & Operators (noise reduction!)
    for punct_attr in [
        "DEFAULT_BRACES",
        "DEFAULT_BRACKETS",
        "DEFAULT_PARENTHS",
        "DEFAULT_COMMA",
        "DEFAULT_DOT",
        "DEFAULT_SEMICOLON",
        "DEFAULT_OPERATION_SIGN",
    ]:
        add_attr(punct_attr, fg=v["fg_muted"])

    # Comments & Doc Comments
    add_attr("DEFAULT_LINE_COMMENT", fg=v["fg_comment"], font_type=2)
    add_attr("DEFAULT_BLOCK_COMMENT", fg=v["fg_comment"], font_type=2)
    add_attr("DEFAULT_DOC_COMMENT", fg=v["fg_comment"], font_type=2)
    add_attr("DEFAULT_DOC_COMMENT_TAG", fg=v["prop"], font_type=2)
    add_attr("DEFAULT_DOC_COMMENT_TAG_VALUE", fg=v["fg_dim"], font_type=2)
    add_attr("DEFAULT_DOC_MARKUP", fg=v["fn"], font_type=2)

    # ---- Java-Specific Fine-Grained Semantic Highlighting ----
    add_attr("JAVA_KEYWORD", fg=v["kw"])
    add_attr("CLASS_NAME_ATTRIBUTES", fg=v["type"])
    add_attr("INTERFACE_NAME_ATTRIBUTES", fg=v["type"])
    add_attr("ABSTRACT_CLASS_NAME_ATTRIBUTES", fg=v["type"])
    add_attr("ENUM_NAME_ATTRIBUTES", fg=v["type"])
    add_attr("ANONYMOUS_CLASS_NAME_ATTRIBUTES", fg=v["type"])
    add_attr("TYPE_PARAMETER_NAME_ATTRIBUTES", fg=v["prop"])  # <T, K, V> ice cyan!
    add_attr("RECORD_NAME_ATTRIBUTES", fg=v["type"])
    add_attr("RECORD_COMPONENT_ATTRIBUTES", fg=v["prop"])

    add_attr("METHOD_DECLARATION_ATTRIBUTES", fg=v["fn"])
    add_attr("METHOD_CALL_ATTRIBUTES", fg=v["fn"])
    add_attr("ABSTRACT_METHOD_ATTRIBUTES", fg=v["fn"])
    add_attr("INHERITED_METHOD_ATTRIBUTES", fg=v["fn"])
    add_attr("STATIC_METHOD_ATTRIBUTES", fg=v["fn"], font_type=2)
    add_attr("STATIC_METHOD_IMPORTED_ATTRIBUTES", fg=v["fn"], font_type=2)
    add_attr("CONSTRUCTOR_DECLARATION_ATTRIBUTES", fg=v["type"])
    add_attr("CONSTRUCTOR_CALL_ATTRIBUTES", fg=v["type"])

    add_attr("ANNOTATION_NAME_ATTRIBUTES", fg=v["anno"])
    add_attr("ANNOTATION_ATTRIBUTE_NAME_ATTRIBUTES", fg=v["prop"])

    add_attr("INSTANCE_FIELD_ATTRIBUTES", fg=v["prop"])
    add_attr("INSTANCE_FINAL_FIELD_ATTRIBUTES", fg=v["prop"])
    add_attr("STATIC_FIELD_ATTRIBUTES", fg=v["prop"], font_type=2)
    add_attr("STATIC_FINAL_FIELD_ATTRIBUTES", fg=v["prop"], font_type=2)
    add_attr("STATIC_FINAL_FIELD_IMPORTED_ATTRIBUTES", fg=v["prop"], font_type=2)

    add_attr("LOCAL_VARIABLE_ATTRIBUTES", fg=v["fg"])
    add_attr("PARAMETER_ATTRIBUTES", fg=v["fg"])
    add_attr("LAMBDA_PARAMETER_ATTRIBUTES", fg=v["fg"])
    add_attr("IMPLICIT_ANONYMOUS_CLASS_PARAMETER_ATTRIBUTES", fg=v["fg_dim"])
    add_attr("REASSIGNED_LOCAL_VARIABLE_ATTRIBUTES", fg=v["fg"], effect_color=v["fg_comment"], effect_type=1)
    add_attr("REASSIGNED_PARAMETER_ATTRIBUTES", fg=v["fg"], effect_color=v["fg_comment"], effect_type=1)

    add_attr("JAVA_STRING", fg=v["str"])
    add_attr("JAVA_VALID_STRING_ESCAPE", fg=v["prop"])
    add_attr("JAVA_INVALID_STRING_ESCAPE", fg=v["err"], effect_color=v["err"], effect_type=2)
    add_attr("JAVA_NUMBER", fg=v["anno"])
    add_attr("JAVA_LINE_COMMENT", fg=v["fg_comment"], font_type=2)
    add_attr("JAVA_BLOCK_COMMENT", fg=v["fg_comment"], font_type=2)
    add_attr("JAVA_DOC_COMMENT", fg=v["fg_comment"], font_type=2)
    add_attr("JAVA_DOC_TAG", fg=v["prop"], font_type=2)
    add_attr("JAVA_DOC_TAG_VALUE", fg=v["fg_dim"], font_type=2)
    add_attr("JAVA_DOC_MARKUP", fg=v["fn"], font_type=2)
    for jp in [
        "JAVA_BRACES",
        "JAVA_BRACKETS",
        "JAVA_PARENTH",
        "JAVA_COMMA",
        "JAVA_DOT",
        "JAVA_SEMICOLON",
        "JAVA_OPERATION_SIGN",
    ]:
        add_attr(jp, fg=v["fg_muted"])

    # ---- Kotlin / Python / JSON / YAML / XML / Diff ----
    add_attr("KOTLIN_ANNOTATION", fg=v["anno"])
    add_attr("KOTLIN_NAMED_ARGUMENT", fg=v["prop"])
    add_attr("KOTLIN_TYPE_PARAMETER", fg=v["prop"])
    add_attr("KOTLIN_SMART_CAST_VALUE", bg=v["diff_add_bg"])
    add_attr("PY.DECORATOR", fg=v["anno"])
    add_attr("PY.KEYWORD_ARGUMENT", fg=v["prop"])
    add_attr("PY.SELF_PARAMETER", fg=v["kw"], font_type=2)
    add_attr("PY.BUILTIN_NAME", fg=v["prop"])
    add_attr("JSON.PROPERTY_KEY", fg=v["prop"])
    add_attr("YAML_SCALAR_KEY", fg=v["prop"])
    add_attr("XML_TAG_NAME", fg=v["anno"])
    add_attr("XML_ATTRIBUTE_NAME", fg=v["prop"])
    add_attr("HTML_TAG_NAME", fg=v["anno"])
    add_attr("HTML_ATTRIBUTE_NAME", fg=v["prop"])
    add_attr("DIFF_INSERTED", bg=v["diff_add_bg"], error_stripe=v["git_add"])
    add_attr("DIFF_DELETED", bg=v["diff_del_bg"], error_stripe=v["git_del"])
    add_attr("DIFF_MODIFIED", bg=v["diff_mod_bg"], error_stripe=v["git_mod"])
    add_attr("DIFF_CONFLICT", bg=v["diff_del_bg"], error_stripe=v["anno"])

    # ---- Integrated Terminal & Run Console (ANSI 16) ----
    add_attr("CONSOLE_NORMAL_OUTPUT", fg=v["fg"])
    add_attr("CONSOLE_SYSTEM_OUTPUT", fg=v["fg_dim"])
    add_attr("CONSOLE_USER_INPUT", fg=v["str"], font_type=2)
    add_attr("CONSOLE_ERROR_OUTPUT", fg=v["err"])
    add_attr("LOG_INFO_OUTPUT", fg=v["fn"])
    add_attr("LOG_WARNING_OUTPUT", fg=v["warn"])
    add_attr("LOG_ERROR_OUTPUT", fg=v["err"])
    add_attr("LOG_VERBOSE_OUTPUT", fg=v["fg_comment"])

    ansi_map = {
        "CONSOLE_BLACK_OUTPUT": a["black"],
        "CONSOLE_RED_OUTPUT": a["red"],
        "CONSOLE_GREEN_OUTPUT": a["green"],
        "CONSOLE_YELLOW_OUTPUT": a["yellow"],
        "CONSOLE_BLUE_OUTPUT": a["blue"],
        "CONSOLE_MAGENTA_OUTPUT": a["magenta"],
        "CONSOLE_CYAN_OUTPUT": a["cyan"],
        "CONSOLE_GRAY_OUTPUT": a["white"],
        "CONSOLE_DARKGRAY_OUTPUT": a["brightBlack"],
        "CONSOLE_RED_BRIGHT_OUTPUT": a["brightRed"],
        "CONSOLE_GREEN_BRIGHT_OUTPUT": a["brightGreen"],
        "CONSOLE_YELLOW_BRIGHT_OUTPUT": a["brightYellow"],
        "CONSOLE_BLUE_BRIGHT_OUTPUT": a["brightBlue"],
        "CONSOLE_MAGENTA_BRIGHT_OUTPUT": a["brightMagenta"],
        "CONSOLE_CYAN_BRIGHT_OUTPUT": a["brightCyan"],
        "CONSOLE_WHITE_OUTPUT": a["brightWhite"],
    }
    for k, col in ansi_map.items():
        add_attr(k, fg=col)

    ET.indent(scheme, space="  ")
    return ET.tostring(scheme, encoding="unicode") + "\n"


def write_idea_plugin() -> Path:
    meta_dir = IDEA_DIR / "META-INF"
    themes_dir = IDEA_DIR / "themes"
    schemes_dir = IDEA_DIR / "schemes"
    for d in (meta_dir, themes_dir, schemes_dir):
        d.mkdir(parents=True, exist_ok=True)

    # pluginIcon.svg
    generate_prism_svg(meta_dir / "pluginIcon.svg")

    # MANIFEST.MF
    (meta_dir / "MANIFEST.MF").write_text(
        "Manifest-Version: 1.0\n"
        "Created-By: Antigravity Prism Theme Builder\n",
        encoding="utf-8",
    )

    # plugin.xml (compatible with IntelliJ IDEA 2022.1 through 2026.x+ and all JetBrains IDEs)
    theme_providers = "\n".join(
        f'    <themeProvider id="{v["id"]}" path="/themes/{v["id"]}.theme.json"/>'
        for v in VARIANTS.values()
    )
    plugin_xml = f"""<idea-plugin>
  <id>com.antigravity.prism.theme</id>
  <name>Antigravity Prism Theme</name>
  <version>{VERSION}</version>
  <vendor email="kelinwu6@gmail.com" url="https://github.com/kelinkelin/antigravity-prism-theme">Antigravity Prism</vendor>
  <description><![CDATA[
    <p><b>Antigravity Prism</b> is an eye-friendly obsidian dark theme family inspired by the Antigravity terminal palette.</p>
    <ul>
      <li><b>Antigravity Prism Obsidian</b> — Balanced daily anti-halation slate (#121318)</li>
      <li><b>Antigravity Prism Deep</b> — Low-glare OLED dark closest to the native terminal (#0E0F13)</li>
      <li><b>Antigravity Prism Mist</b> — Soft lifted slate for marathon code reading (#181A22)</li>
    </ul>
    <p>Tailored specifically for comfortable Java, Kotlin, Python, TypeScript, and terminal reading with muted punctuation noise and harmonized luminance.</p>
  ]]></description>
  <idea-version since-build="221.0"/>
  <depends>com.intellij.modules.platform</depends>
  <extensions defaultExtensionNs="com.intellij">
{theme_providers}
  </extensions>
</idea-plugin>
"""
    (meta_dir / "plugin.xml").write_text(plugin_xml, encoding="utf-8")

    # Write each variant's .theme.json, .xml (inside plugin), and standalone .icls
    for key, v in VARIANTS.items():
        ui_theme = build_idea_ui_theme(v)
        (themes_dir / f"{v['id']}.theme.json").write_text(
            json.dumps(ui_theme, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        scheme_xml = build_idea_editor_scheme_xml(v)
        (themes_dir / f"{v['id']}.xml").write_text(scheme_xml, encoding="utf-8")
        icls_name = f"Antigravity_Prism_{v['short']}.icls"
        (schemes_dir / icls_name).write_text(scheme_xml, encoding="utf-8")

    # Package as installable JetBrains plugin JAR
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    jar_path = DIST_DIR / f"antigravity-prism-idea-{VERSION}.jar"
    with zipfile.ZipFile(jar_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel_dir in ("META-INF", "themes"):
            base = IDEA_DIR / rel_dir
            for file_path in sorted(base.rglob("*")):
                if file_path.is_file():
                    arcname = file_path.relative_to(IDEA_DIR).as_posix()
                    zf.write(file_path, arcname)

    return jar_path


# ---------------------------------------------------------------------------
# 3. Validation
# ---------------------------------------------------------------------------

def validate_outputs(vsix_path: Path, jar_path: Path) -> None:
    # Validate VSIX archive structure and JSON/XML integrity
    with zipfile.ZipFile(vsix_path, "r") as zf:
        names = set(zf.namelist())
        assert "[Content_Types].xml" in names
        assert "extension.vsixmanifest" in names
        assert "extension/package.json" in names
        ET.fromstring(zf.read("[Content_Types].xml"))
        ET.fromstring(zf.read("extension.vsixmanifest"))
        pkg = json.loads(zf.read("extension/package.json"))
        for th in pkg["contributes"]["themes"]:
            rel = "extension/" + th["path"].lstrip("./")
            assert rel in names, f"Missing theme in VSIX: {rel}"
            json.loads(zf.read(rel))

    # Validate IDEA plugin JAR structure and JSON/XML integrity
    with zipfile.ZipFile(jar_path, "r") as zf:
        names = set(zf.namelist())
        assert "META-INF/plugin.xml" in names
        assert "META-INF/MANIFEST.MF" in names
        plugin_root = ET.fromstring(zf.read("META-INF/plugin.xml"))
        for tp in plugin_root.findall(".//themeProvider"):
            tpath = tp.attrib["path"].lstrip("/")
            assert tpath in names, f"Missing theme json in JAR: {tpath}"
            theme_data = json.loads(zf.read(tpath))
            spath = theme_data["editorScheme"].lstrip("/")
            assert spath in names, f"Missing editor scheme in JAR: {spath}"
            ET.fromstring(zf.read(spath))


def main() -> None:
    vsix_path = write_vscode_extension()
    jar_path = write_idea_plugin()
    validate_outputs(vsix_path, jar_path)
    print(f"OK VSIX: {vsix_path} ({vsix_path.stat().st_size:,} bytes)")
    print(f"OK JAR : {jar_path} ({jar_path.stat().st_size:,} bytes)")
    print(f"OK ICLS: {IDEA_DIR / 'schemes'}")


if __name__ == "__main__":
    main()
