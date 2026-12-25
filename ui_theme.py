"""Modern editorial light/dark theme tokens and reusable Tkinter widgets for BriefReady."""

from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont
from typing import Callable, Optional

THEMES = {
    "light": {
        "name": "light",
        "bg": "#f2f5f9",
        "hero_bg": "#183050",
        "hero_fg": "#ffffff",
        "hero_sub": "#c9d6e7",
        "hero_accent": "#5dd39e",
        "panel": "#ffffff",
        "panel_alt": "#f7f9fc",
        "ink": "#16202e",
        "mute": "#5a687b",
        "line": "#dbe2ec",
        "line_strong": "#c3cedd",
        "btn": "#1f3a5f",
        "btn_hover": "#2b4f80",
        "btn_fg": "#ffffff",
        "accent": "#14795a",
        "accent_hover": "#1b946f",
        "c": "#14795a",
        "cbg": "#dcf2e8",
        "u": "#9a5f00",
        "ubg": "#fdefcf",
        "m": "#b3392f",
        "mbg": "#fce1de",
        "tab_bg": "#e6ebf2",
        "tab_active": "#ffffff",
        "input_bg": "#f8fafc",
        "bar_bg": "#e2e8f0",
        "baseline_bar": "#b0bdd0",
        "toast_bg": "#16202e",
        "toast_fg": "#ffffff",
        "shadow": "#e4e9f0",
    },
    "dark": {
        "name": "dark",
        "bg": "#0f141c",
        "hero_bg": "#142030",
        "hero_fg": "#eef3f9",
        "hero_sub": "#9fb0c7",
        "hero_accent": "#5dd39e",
        "panel": "#171f2b",
        "panel_alt": "#1e2838",
        "ink": "#e8edf5",
        "mute": "#96a5ba",
        "line": "#2a3546",
        "line_strong": "#3a4960",
        "btn": "#4f83cc",
        "btn_hover": "#6596da",
        "btn_fg": "#ffffff",
        "accent": "#22a078",
        "accent_hover": "#2cb88b",
        "c": "#4cc38a",
        "cbg": "#16382c",
        "u": "#e6b04a",
        "ubg": "#3d3015",
        "m": "#f58b80",
        "mbg": "#43211e",
        "tab_bg": "#1e2736",
        "tab_active": "#273347",
        "input_bg": "#121822",
        "bar_bg": "#283344",
        "baseline_bar": "#52627a",
        "toast_bg": "#e8edf5",
        "toast_fg": "#111824",
        "shadow": "#0c1017",
    },
}


def pick_fonts(root: tk.Misc) -> dict:
    """Choose the sharpest available serif, sans, and mono fonts on this OS."""
    available = set(tkfont.families(root))

    def choose(candidates, fallback):
        for c in candidates:
            if c in available:
                return c
        return fallback

    serif = choose(["Georgia", "Liberation Serif", "DejaVu Serif"], "Times")
    sans = choose(["Segoe UI", "Inter", "SF Pro Text", "Liberation Sans", "DejaVu Sans"], "Helvetica")
    mono = choose(["Consolas", "SF Mono", "Liberation Mono", "DejaVu Sans Mono"], "Courier")
    return {
        "hero_title": (serif, 20, "bold"),
        "h2": (serif, 14, "bold"),
        "h3": (sans, 10, "bold"),
        "score": (serif, 30, "bold"),
        "kpi": (serif, 19, "bold"),
        "body": (sans, 10),
        "body_bold": (sans, 10, "bold"),
        "small": (sans, 9),
        "small_bold": (sans, 9, "bold"),
        "pill": (sans, 8, "bold"),
        "quote": (serif, 11, "italic"),
        "src": (serif, 11),
        "mono": (mono, 9),
    }


def draw_logo(canvas: tk.Canvas, size: int = 38) -> None:
    """Draw BriefReady's rounded-square checkmark emblem natively on a Canvas."""
    canvas.delete("all")
    s = size
    r = s * 0.24
    # Rounded rect approximation via polygon + ovals
    bg = "#254978"
    canvas.create_oval(0, 0, r * 2, r * 2, fill=bg, outline=bg)
    canvas.create_oval(s - r * 2, 0, s, r * 2, fill=bg, outline=bg)
    canvas.create_oval(0, s - r * 2, r * 2, s, fill=bg, outline=bg)
    canvas.create_oval(s - r * 2, s - r * 2, s, s, fill=bg, outline=bg)
    canvas.create_rectangle(r, 0, s - r, s, fill=bg, outline=bg)
    canvas.create_rectangle(0, r, s, s - r, fill=bg, outline=bg)
    # Three crisp lines
    lw = max(2, round(s * 0.075))
    canvas.create_line(s * 0.28, s * 0.31, s * 0.72, s * 0.31, fill="#ffffff", width=lw, capstyle=tk.ROUND)
    canvas.create_line(s * 0.28, s * 0.50, s * 0.56, s * 0.50, fill="#ffffff", width=lw, capstyle=tk.ROUND)
    canvas.create_line(s * 0.28, s * 0.69, s * 0.64, s * 0.69, fill="#ffffff", width=lw, capstyle=tk.ROUND)
    # Emerald checkmark
    canvas.create_line(
        s * 0.60, s * 0.54, s * 0.70, s * 0.64, s * 0.87, s * 0.44,
        fill="#5dd39e", width=max(2, round(s * 0.085)), capstyle=tk.ROUND, joinstyle=tk.ROUND
    )


def make_button(
    parent: tk.Misc,
    text: str,
    command: Callable[[], None],
    theme: dict,
    fonts: dict,
    variant: str = "primary",
    padx: int = 13,
    pady: int = 6,
) -> tk.Label:
    """Flat, crisp clickable button with smooth hover highlight (works uniformly on Linux/macOS/Windows)."""
    if variant == "primary":
        bg, fg, bd, hover = theme["btn"], theme["btn_fg"], theme["btn"], theme["btn_hover"]
        fnt = fonts["small_bold"]
    elif variant == "accent":
        bg, fg, bd, hover = theme["accent"], "#ffffff", theme["accent"], theme["accent_hover"]
        fnt = fonts["small_bold"]
    elif variant == "hero":
        bg, fg, bd, hover = "#264771", "#ffffff", "#3a6091", "#335a8a"
        fnt = fonts["small_bold"]
    elif variant == "chip_active":
        bg, fg, bd, hover = theme["btn"], theme["btn_fg"], theme["btn"], theme["btn_hover"]
        fnt = fonts["small_bold"]
    else:  # ghost
        bg, fg, bd, hover = theme["panel_alt"], theme["ink"], theme["line_strong"], theme["tab_bg"]
        fnt = fonts["small"]

    lbl = tk.Label(
        parent,
        text=text,
        bg=bg,
        fg=fg,
        font=fnt,
        padx=padx,
        pady=pady,
        cursor="hand2",
        highlightthickness=1,
        highlightbackground=bd,
        highlightcolor=bd,
    )
    lbl.bind("<Enter>", lambda _e: lbl.configure(bg=hover))
    lbl.bind("<Leave>", lambda _e: lbl.configure(bg=bg))
    lbl.bind("<Button-1>", lambda _e: command())
    return lbl


def make_pill(parent: tk.Misc, text: str, fg: str, bg: str, fonts: dict) -> tk.Label:
    return tk.Label(parent, text=text, fg=fg, bg=bg, font=fonts["pill"], padx=7, pady=2)


class Card(tk.Frame):
    """Elevated flat card with subtle 1px hairline border and optional colored accent stripe."""

    def __init__(
        self,
        parent: tk.Misc,
        theme: dict,
        accent: Optional[str] = None,
        bg_key: str = "panel",
        padx: int = 14,
        pady: int = 12,
    ) -> None:
        super().__init__(
            parent,
            bg=theme[bg_key],
            highlightthickness=1,
            highlightbackground=theme["line"],
            highlightcolor=theme["line"],
            bd=0,
        )
        if accent:
            stripe = tk.Frame(self, bg=accent, width=4)
            stripe.pack(side=tk.LEFT, fill=tk.Y)
        self.body = tk.Frame(self, bg=theme[bg_key], padx=padx, pady=pady)
        self.body.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)


class ReadinessGauge(tk.Canvas):
    """Circular readiness arc gauge rendered natively on a Tkinter Canvas."""

    def __init__(self, parent: tk.Misc, theme: dict, fonts: dict, size: int = 112) -> None:
        super().__init__(parent, width=size, height=size, bg=theme["panel"], highlightthickness=0, bd=0)
        self.theme = theme
        self.fonts = fonts
        self.size = size
        self.set_value(0)

    def set_value(self, pct: int) -> None:
        self.delete("all")
        s = self.size
        pad = 10
        color = self.theme["m"] if pct < 50 else (self.theme["u"] if pct < 80 else self.theme["c"])
        # Track ring
        self.create_oval(pad, pad, s - pad, s - pad, outline=self.theme["bar_bg"], width=10)
        # Value arc
        extent = -max(0, min(100, pct)) * 3.6
        if pct > 0:
            self.create_arc(
                pad, pad, s - pad, s - pad,
                start=90, extent=extent, style=tk.ARC,
                outline=color, width=10
            )
        self.create_text(
            s / 2, s / 2 - 4, text=f"{pct}%",
            fill=self.theme["ink"], font=self.fonts["kpi"]
        )
        self.create_text(
            s / 2, s / 2 + 16, text="ready",
            fill=self.theme["mute"], font=self.fonts["pill"]
        )


class ScrollableFrame(tk.Frame):
    """Clean vertical scrolling frame with mouse-wheel support."""

    def __init__(self, parent: tk.Misc, bg: str) -> None:
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.vbar = tk.Scrollbar(self, orient=tk.VERTICAL, command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=bg)

        self.inner_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.vbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.vbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.inner.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<Enter>", self._bind_wheel)
        self.canvas.bind("<Leave>", self._unbind_wheel)

    def _on_inner_configure(self, _e) -> None:
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, e) -> None:
        self.canvas.itemconfigure(self.inner_id, width=e.width)

    def _on_wheel(self, e) -> None:
        if e.num == 4:
            self.canvas.yview_scroll(-3, "units")
        elif e.num == 5:
            self.canvas.yview_scroll(3, "units")
        elif e.delta:
            self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")

    def _bind_wheel(self, _e) -> None:
        self.canvas.bind_all("<MouseWheel>", self._on_wheel)
        self.canvas.bind_all("<Button-4>", self._on_wheel)
        self.canvas.bind_all("<Button-5>", self._on_wheel)

    def _unbind_wheel(self, _e) -> None:
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")

    def scroll_top(self) -> None:
        self.canvas.yview_moveto(0)


class AccuracyChart(tk.Canvas):
    """Horizontal Before vs After accuracy bar chart drawn natively on Canvas."""

    def __init__(self, parent: tk.Misc, theme: dict, fonts: dict, rows: list, width: int = 480, height: int = 215) -> None:
        super().__init__(parent, width=width, height=height, bg=theme["panel"], highlightthickness=0, bd=0)
        self.theme = theme
        self.fonts = fonts
        self.rows = rows
        self.bind("<Configure>", lambda _e: self.redraw())
        self.redraw()

    def redraw(self) -> None:
        self.delete("all")
        w = max(360, self.winfo_width() or 480)
        left = 108
        right = 56
        bar_w = max(120, w - left - right)
        y = 20
        step = 38

        for label, before, after in self.rows:
            self.create_text(8, y + 10, text=label, anchor="w", fill=self.theme["ink"], font=self.fonts["small_bold"])
            # Before track + fill
            self.create_rectangle(left, y, left + bar_w, y + 10, fill=self.theme["bar_bg"], outline="")
            bw = bar_w * (before / 100.0)
            self.create_rectangle(left, y, left + bw, y + 10, fill=self.theme["baseline_bar"], outline="")
            self.create_text(left + bar_w + 8, y + 5, text=f"{before:.1f}%", anchor="w", fill=self.theme["mute"], font=self.fonts["pill"])
            # After track + fill
            self.create_rectangle(left, y + 13, left + bar_w, y + 23, fill=self.theme["bar_bg"], outline="")
            aw = bar_w * (after / 100.0)
            self.create_rectangle(left, y + 13, left + aw, y + 23, fill=self.theme["c"], outline="")
            self.create_text(left + bar_w + 8, y + 18, text=f"{after:.1f}%", anchor="w", fill=self.theme["c"], font=self.fonts["pill"])
            y += step

        # Legend
        ly = y + 8
        self.create_rectangle(left, ly, left + 12, ly + 8, fill=self.theme["baseline_bar"], outline="")
        self.create_text(left + 17, ly + 4, text="Before (original rules)", anchor="w", fill=self.theme["mute"], font=self.fonts["pill"])
        self.create_rectangle(left + 165, ly, left + 177, ly + 8, fill=self.theme["c"], outline="")
        self.create_text(left + 182, ly + 4, text="After (current Python engine)", anchor="w", fill=self.theme["c"], font=self.fonts["pill"])
