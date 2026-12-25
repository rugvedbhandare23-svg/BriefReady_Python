#!/usr/bin/env python3
"""BriefReady — Pure-Python desktop app (Tkinter) + CLI mode.

Zero external dependencies: runs on Python 3.10+ standard library only.
Usage:
    python3 app.py                 # Launch modern Tkinter GUI
    python3 app.py --cli           # Run interactively in terminal
    python3 app.py --sample 3      # Analyze built-in sample (0-3) in terminal
    python3 app.py --benchmark     # Print 40-request labelled accuracy report
    python3 app.py --file msg.txt  # Analyze a text file in terminal
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

from engine import (
    BASELINE_BENCHMARK,
    CORE_DIMS,
    D,
    SAMPLES,
    STATUS_LABELS,
    BriefState,
    analyze,
    build_answer_sheet_html,
    build_answer_sheet_txt,
    evaluate_dataset,
    parse_client_answers,
)
from ui_theme import (
    THEMES,
    AccuracyChart,
    Card,
    ReadinessGauge,
    ScrollableFrame,
    draw_logo,
    make_button,
    make_pill,
    pick_fonts,
)


class BriefReadyApp:
    """Modern editorial desktop GUI for BriefReady."""

    def __init__(self, root: tk.Tk, initial_sample: int = 1) -> None:
        self.root = root
        self.root.title("BriefReady — Turn messy requests into honest briefs")
        self.root.geometry("1160x780")
        self.root.minsize(900, 620)

        self.theme_name = "light"
        self.theme = THEMES[self.theme_name]
        self.fonts = pick_fonts(root)

        self.state: BriefState = analyze(SAMPLES[initial_sample][1])
        self.active_tab = "review"
        self.filter_status = "all"
        self.finding_cards: dict[str, tk.Frame] = {}
        self.highlighted_id: str | None = None
        self.paste_open = False
        self.toast_job: str | None = None
        self.bench_cache: dict | None = None

        self._build_shell(initial_text=SAMPLES[initial_sample][1])
        self._render_all()

    # ------------------------------------------------------------------ layout
    def _build_shell(self, initial_text: str = "") -> None:
        for child in self.root.winfo_children():
            child.destroy()

        t = self.theme
        self.root.configure(bg=t["bg"])

        # Top Hero Bar
        hero = tk.Frame(self.root, bg=t["hero_bg"], padx=22, pady=13)
        hero.pack(fill=tk.X)

        left = tk.Frame(hero, bg=t["hero_bg"])
        left.pack(side=tk.LEFT, fill=tk.Y)
        logo = tk.Canvas(left, width=40, height=40, bg=t["hero_bg"], highlightthickness=0, bd=0)
        logo.pack(side=tk.LEFT, padx=(0, 12))
        draw_logo(logo, 40)

        titles = tk.Frame(left, bg=t["hero_bg"])
        titles.pack(side=tk.LEFT)
        tk.Label(
            titles, text="BriefReady", bg=t["hero_bg"], fg=t["hero_fg"],
            font=self.fonts["hero_title"], anchor="w"
        ).pack(anchor="w")
        tk.Label(
            titles,
            text="Every point marked Confirmed, Unclear, or Missing — tied verbatim to the client’s own words.",
            bg=t["hero_bg"], fg=t["hero_sub"], font=self.fonts["small"], anchor="w"
        ).pack(anchor="w")

        right = tk.Frame(hero, bg=t["hero_bg"])
        right.pack(side=tk.RIGHT)
        make_button(
            right, "Benchmark (40 req)", lambda: self._switch_tab("benchmark"),
            t, self.fonts, variant="hero", padx=11, pady=5
        ).pack(side=tk.LEFT, padx=(0, 8))
        theme_lbl = "Dark mode" if self.theme_name == "light" else "Light mode"
        make_button(
            right, theme_lbl, self._toggle_theme,
            t, self.fonts, variant="hero", padx=11, pady=5
        ).pack(side=tk.LEFT)

        # Bottom Status / Toast Bar (packed before expanding main frame so it is always visible)
        bar = tk.Frame(self.root, bg=t["panel"], highlightthickness=1, highlightbackground=t["line"], padx=18, pady=5)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        self.status_lbl = tk.Label(
            bar, text="Ready — paste any English or Hinglish request and click Review Request.",
            bg=t["panel"], fg=t["mute"], font=self.fonts["small"], anchor="w"
        )
        self.status_lbl.pack(side=tk.LEFT)
        tk.Label(
            bar, text="BriefReady Python Edition · MIT Licence",
            bg=t["panel"], fg=t["mute"], font=self.fonts["pill"], anchor="e"
        ).pack(side=tk.RIGHT)

        # Main Container
        self.main = tk.Frame(self.root, bg=t["bg"], padx=18, pady=12)
        self.main.pack(fill=tk.BOTH, expand=True)

        # Request Input Card
        inp_card = Card(self.main, t, padx=14, pady=10)
        inp_card.pack(fill=tk.X, pady=(0, 10))
        top_row = tk.Frame(inp_card.body, bg=t["panel"])
        top_row.pack(fill=tk.X, pady=(0, 5))
        tk.Label(
            top_row, text="Client request (chat message, email, or Hinglish note)",
            bg=t["panel"], fg=t["mute"], font=self.fonts["small_bold"]
        ).pack(side=tk.LEFT)
        tk.Label(
            top_row, text="100% offline · pure Python · nothing invented",
            bg=t["panel"], fg=t["c"], font=self.fonts["pill"]
        ).pack(side=tk.RIGHT)

        self.src_text = tk.Text(
            inp_card.body, height=3, wrap=tk.WORD, bg=t["input_bg"], fg=t["ink"],
            insertbackground=t["ink"], font=self.fonts["src"], relief=tk.FLAT,
            highlightthickness=1, highlightbackground=t["line"], highlightcolor=t["btn"],
            padx=10, pady=7, undo=True,
        )
        self.src_text.pack(fill=tk.X)
        if initial_text:
            self.src_text.insert("1.0", initial_text)

        act_row = tk.Frame(inp_card.body, bg=t["panel"])
        act_row.pack(fill=tk.X, pady=(8, 0))
        make_button(
            act_row, "Review Request", self._on_review,
            t, self.fonts, variant="accent", padx=16, pady=6
        ).pack(side=tk.LEFT, padx=(0, 12))
        tk.Label(act_row, text="Try sample:", bg=t["panel"], fg=t["mute"], font=self.fonts["small"]).pack(side=tk.LEFT, padx=(0, 6))
        for i, (label, _txt) in enumerate(SAMPLES):
            make_button(
                act_row, label, lambda idx=i: self._load_sample(idx),
                t, self.fonts, variant="ghost", padx=10, pady=4
            ).pack(side=tk.LEFT, padx=(0, 5))
        make_button(
            act_row, "Clear", self._clear_input,
            t, self.fonts, variant="ghost", padx=10, pady=4
        ).pack(side=tk.RIGHT)

        # Segmented Tab Bar
        tab_bar = tk.Frame(self.main, bg=t["tab_bg"], padx=4, pady=4)
        tab_bar.pack(fill=tk.X, pady=(0, 10))
        self.tab_buttons: dict[str, tk.Label] = {}
        tab_defs = [
            ("review", "Overview & Review"),
            ("questions", "Client Questions"),
            ("brief", "Draft Brief"),
            ("benchmark", "Accuracy Benchmark"),
        ]
        for key, label in tab_defs:
            lbl = tk.Label(
                tab_bar, text=label, font=self.fonts["small_bold"],
                padx=16, pady=7, cursor="hand2"
            )
            lbl.pack(side=tk.LEFT, padx=(0, 4))
            lbl.bind("<Button-1>", lambda _e, k=key: self._switch_tab(k))
            self.tab_buttons[key] = lbl

        self.header_badge = tk.Label(
            tab_bar, text="", bg=t["tab_bg"], fg=t["mute"], font=self.fonts["small_bold"], padx=10
        )
        self.header_badge.pack(side=tk.RIGHT)

        # Workspace Content Frame
        self.workspace = tk.Frame(self.main, bg=t["bg"])
        self.workspace.pack(fill=tk.BOTH, expand=True)

    # ------------------------------------------------------------------ actions
    def _toast(self, msg: str) -> None:
        self.status_lbl.configure(text=msg, fg=self.theme["c"])
        if self.toast_job:
            self.root.after_cancel(self.toast_job)
        self.toast_job = self.root.after(
            3200, lambda: self.status_lbl.configure(fg=self.theme["mute"])
        )

    def _copy(self, text: str, label: str = "Copied to clipboard") -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update_idletasks()
        self._toast(f"✓ {label}")

    def _toggle_theme(self) -> None:
        current_text = self.src_text.get("1.0", "end-1c")
        self.theme_name = "dark" if self.theme_name == "light" else "light"
        self.theme = THEMES[self.theme_name]
        self._build_shell(initial_text=current_text)
        self._render_all()
        self._toast(f"Switched to {self.theme_name} theme")

    def _load_sample(self, idx: int) -> None:
        label, txt = SAMPLES[idx]
        self.src_text.delete("1.0", tk.END)
        self.src_text.insert("1.0", txt)
        self._on_review()
        self._toast(f"Loaded sample: {label}")

    def _clear_input(self) -> None:
        self.src_text.delete("1.0", tk.END)
        self.src_text.focus_set()

    def _on_review(self) -> None:
        raw = self.src_text.get("1.0", "end-1c").strip()
        if not raw:
            self._toast("Paste a client request first")
            return
        self.state = analyze(raw)
        self.filter_status = "all"
        self.paste_open = False
        self.highlighted_id = None
        if self.active_tab == "benchmark":
            self.active_tab = "review"
        self._render_all()
        self._toast(f"Reviewed {self.state.project_type} — {self.state.readiness()}% ready to quote")

    def _switch_tab(self, tab: str) -> None:
        self.active_tab = tab
        self._render_all()

    def _set_filter(self, flt: str) -> None:
        self.filter_status = flt
        self._render_workspace()

    def _jump_to_finding(self, fid: str) -> None:
        self.filter_status = "all"
        self.highlighted_id = fid
        self._render_workspace()
        card = self.finding_cards.get(fid)
        if card and hasattr(self, "finds_scroll"):
            self.root.update_idletasks()
            total_h = max(1, self.finds_scroll.inner.winfo_height())
            y = card.winfo_y()
            self.finds_scroll.canvas.yview_moveto(max(0.0, (y - 10) / total_h))

    # ------------------------------------------------------------------ render
    def _update_tab_styles(self) -> None:
        t = self.theme
        for k, lbl in self.tab_buttons.items():
            if k == self.active_tab:
                lbl.configure(bg=t["tab_active"], fg=t["ink"])
            else:
                lbl.configure(bg=t["tab_bg"], fg=t["mute"])
        # Quick summary in tab bar right side
        st = self.state
        open_q = sum(1 for q in st.questions if not st.answers.get(q.id, "").strip())
        self.header_badge.configure(
            text=f"{st.project_type}  ·  {st.readiness()}% ready  ·  {open_q} open question{'s' if open_q != 1 else ''}"
        )

    def _render_all(self) -> None:
        self._update_tab_styles()
        self._render_workspace()

    def _render_workspace(self) -> None:
        for child in self.workspace.winfo_children():
            child.destroy()
        if self.active_tab == "review":
            self._render_review_tab()
        elif self.active_tab == "questions":
            self._render_questions_tab()
        elif self.active_tab == "brief":
            self._render_brief_tab()
        else:
            self._render_benchmark_tab()

    # Tab 1: Overview & Review
    def _render_review_tab(self) -> None:
        t = self.theme
        st = self.state
        self.finding_cards = {}

        split = tk.Frame(self.workspace, bg=t["bg"])
        split.pack(fill=tk.BOTH, expand=True)
        split.columnconfigure(0, weight=1, uniform="col")
        split.columnconfigure(1, weight=1, uniform="col")
        split.rowconfigure(0, weight=1)

        # LEFT COLUMN: Original Wording + Highlights + Provenance
        left = tk.Frame(split, bg=t["bg"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 7))

        orig_card = Card(left, t, padx=16, pady=14)
        orig_card.pack(fill=tk.BOTH, expand=True)

        hdr = tk.Frame(orig_card.body, bg=t["panel"])
        hdr.pack(fill=tk.X, pady=(0, 8))
        tk.Label(hdr, text="Original wording", bg=t["panel"], fg=t["ink"], font=self.fonts["h2"]).pack(side=tk.LEFT)
        make_pill(hdr, "Click highlight to jump", t["mute"], t["panel_alt"], self.fonts).pack(side=tk.RIGHT)

        ok_q, tot_q = st.provenance()
        prov_box = tk.Frame(orig_card.body, bg=t["cbg"], padx=10, pady=7)
        prov_box.pack(side=tk.BOTTOM, fill=tk.X, pady=(6, 0))
        tk.Label(
            prov_box,
            text=f"✓ Provenance check: {ok_q} of {tot_q} quotes found word for word in your request. Nothing invented.",
            bg=t["cbg"], fg=t["c"], font=self.fonts["small_bold"], anchor="w", wraplength=460, justify=tk.LEFT
        ).pack(anchor="w")

        legend = tk.Frame(orig_card.body, bg=t["panel"])
        legend.pack(side=tk.BOTTOM, fill=tk.X, pady=(8, 2))
        make_pill(legend, "Confirmed", t["c"], t["cbg"], self.fonts).pack(side=tk.LEFT, padx=(0, 6))
        make_pill(legend, "Unclear", t["u"], t["ubg"], self.fonts).pack(side=tk.LEFT, padx=(0, 6))
        make_pill(legend, "Missing", t["m"], t["mbg"], self.fonts).pack(side=tk.LEFT)

        orig_box = tk.Text(
            orig_card.body, height=8, wrap=tk.WORD, bg=t["panel_alt"], fg=t["ink"],
            font=self.fonts["src"], relief=tk.FLAT,
            highlightthickness=1, highlightbackground=t["line"],
            padx=12, pady=12, cursor="arrow", spacing2=4, spacing3=4,
        )
        orig_box.pack(fill=tk.BOTH, expand=True)
        orig_box.tag_configure("confirmed", background=t["cbg"], foreground=t["ink"], underline=True)
        orig_box.tag_configure("unclear", background=t["ubg"], foreground=t["ink"], underline=True)

        spans = sorted([f for f in st.findings if f.idx is not None], key=lambda x: x.idx or 0)
        pos = 0
        for f in spans:
            idx = f.idx or 0
            if idx > pos:
                orig_box.insert(tk.END, st.src[pos:idx])
            tag_id = f"fid_{f.id}"
            orig_box.insert(tk.END, st.src[idx : idx + len(f.quote)], (f.status, tag_id))
            orig_box.tag_bind(tag_id, "<Button-1>", lambda _e, fid=f.id: self._jump_to_finding(fid))
            orig_box.tag_bind(tag_id, "<Enter>", lambda _e: orig_box.configure(cursor="hand2"))
            orig_box.tag_bind(tag_id, "<Leave>", lambda _e: orig_box.configure(cursor="arrow"))
            pos = idx + len(f.quote)
        if pos < len(st.src):
            orig_box.insert(tk.END, st.src[pos:])
        orig_box.configure(state=tk.DISABLED)

        # RIGHT COLUMN: Readiness Gauge + Findings List
        right = tk.Frame(split, bg=t["bg"])
        right.grid(row=0, column=1, sticky="nsew", padx=(7, 0))

        # Score Card
        score_card = Card(right, t, padx=14, pady=10)
        score_card.pack(fill=tk.X, pady=(0, 10))
        score_row = tk.Frame(score_card.body, bg=t["panel"])
        score_row.pack(fill=tk.X)

        gauge = ReadinessGauge(score_row, t, self.fonts, size=104)
        gauge.set_value(st.readiness())
        gauge.pack(side=tk.LEFT, padx=(0, 14))

        meta = tk.Frame(score_row, bg=t["panel"])
        meta.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tk.Label(meta, text="READINESS TO QUOTE", bg=t["panel"], fg=t["mute"], font=self.fonts["pill"]).pack(anchor="w")
        tk.Label(
            meta, text=st.verdict(), bg=t["panel"], fg=t["ink"],
            font=self.fonts["h3"], wraplength=300, justify=tk.LEFT
        ).pack(anchor="w", pady=(3, 8))

        cnt_c = sum(1 for f in st.findings if f.status == "confirmed")
        cnt_u = sum(1 for f in st.findings if f.status == "unclear")
        cnt_m = sum(1 for f in st.findings if f.status == "missing")
        pills = tk.Frame(meta, bg=t["panel"])
        pills.pack(anchor="w")
        make_pill(pills, f"Confirmed {cnt_c}", t["c"], t["cbg"], self.fonts).pack(side=tk.LEFT, padx=(0, 5))
        make_pill(pills, f"Unclear {cnt_u}", t["u"], t["ubg"], self.fonts).pack(side=tk.LEFT, padx=(0, 5))
        make_pill(pills, f"Missing {cnt_m}", t["m"], t["mbg"], self.fonts).pack(side=tk.LEFT)

        # Findings Card with Scrollable List
        finds_wrap = Card(right, t, padx=12, pady=10)
        finds_wrap.pack(fill=tk.BOTH, expand=True)

        fh = tk.Frame(finds_wrap.body, bg=t["panel"])
        fh.pack(fill=tk.X, pady=(0, 8))
        tk.Label(fh, text="Review findings", bg=t["panel"], fg=t["ink"], font=self.fonts["h2"]).pack(side=tk.LEFT)

        chips = tk.Frame(fh, bg=t["panel"])
        chips.pack(side=tk.RIGHT)
        for key, text in [
            ("all", f"All {len(st.findings)}"),
            ("unclear", f"Unclear {cnt_u}"),
            ("missing", f"Missing {cnt_m}"),
            ("confirmed", f"Confirmed {cnt_c}"),
        ]:
            make_button(
                chips, text, lambda k=key: self._set_filter(k), t, self.fonts,
                variant="chip_active" if self.filter_status == key else "ghost",
                padx=8, pady=3
            ).pack(side=tk.LEFT, padx=(4, 0))

        self.finds_scroll = ScrollableFrame(finds_wrap.body, bg=t["panel"])
        self.finds_scroll.pack(fill=tk.BOTH, expand=True)

        order = {"unclear": 0, "missing": 1, "confirmed": 2}
        items = [f for f in st.findings if self.filter_status == "all" or f.status == self.filter_status]
        items.sort(key=lambda x: order[x.status])

        for f in items:
            acc = t["c"] if f.status == "confirmed" else (t["u"] if f.status == "unclear" else t["m"])
            pbg = t["cbg"] if f.status == "confirmed" else (t["ubg"] if f.status == "unclear" else t["mbg"])
            fc = Card(self.finds_scroll.inner, t, accent=acc, bg_key="panel_alt", padx=11, pady=8)
            if f.id == self.highlighted_id:
                fc.configure(highlightthickness=2, highlightbackground=t["btn"])
            fc.pack(fill=tk.X, pady=(0, 6), padx=(0, 4))
            self.finding_cards[f.id] = fc

            top = tk.Frame(fc.body, bg=t["panel_alt"])
            top.pack(fill=tk.X)
            make_pill(top, STATUS_LABELS[f.status], acc, pbg, self.fonts).pack(side=tk.LEFT, padx=(0, 8))
            tk.Label(top, text=f.label, bg=t["panel_alt"], fg=t["ink"], font=self.fonts["body_bold"]).pack(side=tk.LEFT)

            if f.quote:
                tk.Label(
                    fc.body, text=f"“{f.quote}”", bg=t["panel_alt"], fg=t["ink"],
                    font=self.fonts["quote"], anchor="w", justify=tk.LEFT, wraplength=400
                ).pack(anchor="w", pady=(3, 1))
            note = D[f.dim]["r"] if f.status == "missing" else (
                "Not specific enough to build from." if f.status == "unclear" else "Stated in the request."
            )
            tk.Label(
                fc.body, text=note, bg=t["panel_alt"], fg=t["mute"],
                font=self.fonts["small"], anchor="w", justify=tk.LEFT, wraplength=400
            ).pack(anchor="w")

    # Tab 2: Client Questions + Export & Paste-Back Loop
    def _render_questions_tab(self) -> None:
        t = self.theme
        st = self.state

        outer = Card(self.workspace, t, padx=16, pady=12)
        outer.pack(fill=tk.BOTH, expand=True)

        hdr = tk.Frame(outer.body, bg=t["panel"])
        hdr.pack(fill=tk.X, pady=(0, 8))
        tk.Label(hdr, text="Questions for the client", bg=t["panel"], fg=t["ink"], font=self.fonts["h2"]).pack(side=tk.LEFT)
        tk.Label(
            hdr,
            text="Most important first — type answers directly or export an answer sheet.",
            bg=t["panel"], fg=t["mute"], font=self.fonts["small"]
        ).pack(side=tk.LEFT, padx=(12, 0))

        # Action toolbar
        bar = tk.Frame(outer.body, bg=t["panel"])
        bar.pack(fill=tk.X, pady=(0, 10))
        make_button(bar, "Copy Message to Client", self._copy_questions_msg, t, self.fonts, variant="primary").pack(side=tk.LEFT, padx=(0, 6))
        make_button(bar, "Export Sheet (.txt)", self._export_sheet_txt, t, self.fonts, variant="ghost").pack(side=tk.LEFT, padx=(0, 6))
        make_button(bar, "Export Sheet (.html)", self._export_sheet_html, t, self.fonts, variant="ghost").pack(side=tk.LEFT, padx=(0, 6))
        make_button(
            bar, "Hide Paste Box" if self.paste_open else "Paste Answers",
            self._toggle_paste_box, t, self.fonts,
            variant="accent" if not self.paste_open else "ghost"
        ).pack(side=tk.LEFT)

        # Collapsible Paste Answers Drawer
        if self.paste_open:
            pbox = Card(outer.body, t, accent=t["accent"], bg_key="panel_alt", padx=12, pady=10)
            pbox.pack(fill=tk.X, pady=(0, 10))
            tk.Label(
                pbox.body,
                text="Paste client’s filled answers (supports Q1/A1 format from the answer sheet or numbered list 1. ...)",
                bg=t["panel_alt"], fg=t["ink"], font=self.fonts["small_bold"]
            ).pack(anchor="w", pady=(0, 5))
            self.paste_text = tk.Text(
                pbox.body, height=4, wrap=tk.WORD, bg=t["panel"], fg=t["ink"],
                insertbackground=t["ink"], font=self.fonts["small"], relief=tk.FLAT,
                highlightthickness=1, highlightbackground=t["line"], padx=8, pady=6
            )
            self.paste_text.pack(fill=tk.X)
            self.paste_text.focus_set()
            prow = tk.Frame(pbox.body, bg=t["panel_alt"])
            prow.pack(fill=tk.X, pady=(7, 0))
            make_button(prow, "Apply Answers to Brief", self._apply_pasted_answers, t, self.fonts, variant="accent").pack(side=tk.LEFT, padx=(0, 6))
            make_button(prow, "Cancel", self._toggle_paste_box, t, self.fonts, variant="ghost").pack(side=tk.LEFT)

        scroll = ScrollableFrame(outer.body, bg=t["panel"])
        scroll.pack(fill=tk.BOTH, expand=True)

        if not st.questions:
            tk.Label(
                scroll.inner,
                text="No open questions — every key decision is already stated in the request!",
                bg=t["panel"], fg=t["c"], font=self.fonts["h3"], pady=24
            ).pack()
            return

        for i, q in enumerate(st.questions, start=1):
            cur_ans = st.answers.get(q.id, "")
            pri = "High" if q.w >= 4 else ("Medium" if q.w >= 3 else "Low")
            pfg = t["m"] if q.w >= 4 else (t["u"] if q.w >= 3 else t["c"])
            pbg = t["mbg"] if q.w >= 4 else (t["ubg"] if q.w >= 3 else t["cbg"])
            accent = t["c"] if cur_ans.strip() else pfg

            qc = Card(scroll.inner, t, accent=accent, bg_key="panel_alt", padx=12, pady=10)
            qc.pack(fill=tk.X, pady=(0, 8), padx=(0, 4))

            top = tk.Frame(qc.body, bg=t["panel_alt"])
            top.pack(fill=tk.X)
            tk.Label(top, text=f"{i}. {q.text}", bg=t["panel_alt"], fg=t["ink"], font=self.fonts["body_bold"], wraplength=780, justify=tk.LEFT).pack(side=tk.LEFT)
            if cur_ans.strip():
                make_pill(top, "Answered", t["c"], t["cbg"], self.fonts).pack(side=tk.RIGHT, padx=(6, 0))
            make_pill(top, pri, pfg, pbg, self.fonts).pack(side=tk.RIGHT)

            note = f"You wrote: “{q.quote}”" if q.quote else q.why
            tk.Label(qc.body, text=note, bg=t["panel_alt"], fg=t["mute"], font=self.fonts["small"], anchor="w", justify=tk.LEFT, wraplength=850).pack(anchor="w", pady=(3, 6))

            var = tk.StringVar(value=cur_ans)
            ent = tk.Entry(
                qc.body, textvariable=var, bg=t["panel"], fg=t["ink"], insertbackground=t["ink"],
                font=self.fonts["body"], relief=tk.FLAT,
                highlightthickness=1, highlightbackground=t["line"], highlightcolor=t["btn"]
            )
            ent.pack(fill=tk.X, ipady=6)

            def on_edit(*_args, qid=q.id, v=var, pill_parent=top):
                val = v.get()
                st.answers[qid] = val
                st.edits.pop("cl", None)
                self._update_tab_styles()

            var.trace_add("write", on_edit)

    def _copy_questions_msg(self) -> None:
        if not self.state.questions:
            self._toast("Nothing to ask")
            return
        self._copy(self.state.questions_message(), "Copied client message")

    def _export_sheet_txt(self) -> None:
        if not self.state.questions:
            self._toast("No open questions to export")
            return
        path = filedialog.asksaveasfilename(
            title="Save plain-text client answer sheet",
            defaultextension=".txt",
            initialfile="client-answer-sheet.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if not path:
            return
        Path(path).write_text(build_answer_sheet_txt(self.state), encoding="utf-8")
        self._toast(f"✓ Saved {Path(path).name}")

    def _export_sheet_html(self) -> None:
        if not self.state.questions:
            self._toast("No open questions to export")
            return
        path = filedialog.asksaveasfilename(
            title="Save standalone HTML client answer sheet",
            defaultextension=".html",
            initialfile="client-answer-sheet.html",
            filetypes=[("HTML files", "*.html"), ("All files", "*.*")],
        )
        if not path:
            return
        Path(path).write_text(build_answer_sheet_html(self.state), encoding="utf-8")
        self._toast(f"✓ Saved {Path(path).name}")

    def _toggle_paste_box(self) -> None:
        self.paste_open = not self.paste_open
        self._render_questions_tab_refresh()

    def _render_questions_tab_refresh(self) -> None:
        for child in self.workspace.winfo_children():
            child.destroy()
        self._render_questions_tab()

    def _apply_pasted_answers(self) -> None:
        raw = self.paste_text.get("1.0", "end-1c")
        n = parse_client_answers(self.state, raw)
        if not n:
            messagebox.showinfo(
                "Could not match answers",
                "Use Q1:/A1: format (from the exported answer sheet) or a numbered list:\n\n1. 5 pages\n2. ₹40,000",
            )
            return
        self.paste_open = False
        self._render_all()
        self._toast(f"✓ Mapped {n} of {len(self.state.questions)} answers — brief updated ({self.state.readiness()}% ready)")

    # Tab 3: Draft Brief
    def _render_brief_tab(self) -> None:
        t = self.theme
        st = self.state

        outer = Card(self.workspace, t, padx=16, pady=12)
        outer.pack(fill=tk.BOTH, expand=True)

        hdr = tk.Frame(outer.body, bg=t["panel"])
        hdr.pack(fill=tk.X, pady=(0, 8))
        tk.Label(hdr, text="Editable draft brief", bg=t["panel"], fg=t["ink"], font=self.fonts["h2"]).pack(side=tk.LEFT)
        tk.Label(
            hdr, text="Only confirmed details and client answers are filled in.",
            bg=t["panel"], fg=t["mute"], font=self.fonts["small"]
        ).pack(side=tk.LEFT, padx=(12, 0))

        bar = tk.Frame(outer.body, bg=t["panel"])
        bar.pack(fill=tk.X, pady=(0, 10))
        make_button(bar, "Copy Brief (Markdown)", lambda: self._copy(st.brief_md(), "Copied Markdown brief"), t, self.fonts, variant="primary").pack(side=tk.LEFT, padx=(0, 6))
        make_button(bar, "Save .md File", self._save_brief_md, t, self.fonts, variant="ghost").pack(side=tk.LEFT, padx=(0, 6))
        make_button(bar, "Reset Edits", self._reset_edits, t, self.fonts, variant="ghost").pack(side=tk.LEFT)

        scroll = ScrollableFrame(outer.body, bg=t["panel"])
        scroll.pack(fill=tk.BOTH, expand=True)

        grid = tk.Frame(scroll.inner, bg=t["panel"])
        grid.pack(fill=tk.X, padx=(0, 6))
        grid.columnconfigure(0, weight=1, uniform="b")
        grid.columnconfigure(1, weight=1, uniform="b")

        for idx, k in enumerate(CORE_DIMS):
            v = st.value_for(k)
            cur = st.field_value(k)
            is_ok = v["ok"]
            r, c = divmod(idx, 2)
            box = Card(
                grid, t,
                accent=t["c"] if is_ok else t["m"],
                bg_key="panel_alt", padx=10, pady=8
            )
            box.grid(row=r, column=c, sticky="nsew", padx=(0 if c == 0 else 5, 5 if c == 0 else 0), pady=(0, 8))

            top = tk.Frame(box.body, bg=t["panel_alt"])
            top.pack(fill=tk.X, pady=(0, 4))
            make_pill(
                top, "Confirmed" if is_ok else "To confirm",
                t["c"] if is_ok else t["m"],
                t["cbg"] if is_ok else t["mbg"],
                self.fonts
            ).pack(side=tk.LEFT, padx=(0, 7))
            tk.Label(top, text=D[k]["l"], bg=t["panel_alt"], fg=t["ink"], font=self.fonts["small_bold"]).pack(side=tk.LEFT)

            var = tk.StringVar(value=cur)
            ent = tk.Entry(
                box.body, textvariable=var, bg=t["panel"], fg=t["ink"], insertbackground=t["ink"],
                font=self.fonts["small"], relief=tk.FLAT,
                highlightthickness=1, highlightbackground=t["line"] if cur != "To be confirmed" else t["m"]
            )
            ent.pack(fill=tk.X, ipady=5)

            def on_field(*_args, dim=k, vref=var, eref=ent):
                val = vref.get()
                st.edits[f"f:{dim}"] = val
                eref.configure(highlightbackground=t["m"] if val.strip() == "To be confirmed" else t["line"])

            var.trace_add("write", on_field)

            if v["hint"]:
                tk.Label(
                    box.body, text=v["hint"], bg=t["panel_alt"], fg=t["u"],
                    font=self.fonts["pill"], anchor="w", justify=tk.LEFT, wraplength=420
                ).pack(anchor="w", pady=(3, 0))

        # Deliverables Checklist
        cl_card = Card(scroll.inner, t, bg_key="panel_alt", padx=12, pady=10)
        cl_card.pack(fill=tk.X, pady=(4, 6), padx=(0, 6))
        tk.Label(cl_card.body, text="Deliverables checklist", bg=t["panel_alt"], fg=t["ink"], font=self.fonts["h3"]).pack(anchor="w", pady=(0, 5))
        cl_txt = tk.Text(
            cl_card.body, height=9, wrap=tk.WORD, bg=t["panel"], fg=t["ink"],
            insertbackground=t["ink"], font=self.fonts["mono"], relief=tk.FLAT,
            highlightthickness=1, highlightbackground=t["line"], padx=10, pady=8
        )
        cl_txt.pack(fill=tk.X)
        cl_txt.insert("1.0", st.checklist_value())
        cl_txt.bind("<KeyRelease>", lambda _e: st.edits.__setitem__("cl", cl_txt.get("1.0", "end-1c")))

    def _save_brief_md(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Save draft brief as Markdown",
            defaultextension=".md",
            initialfile="project-brief.md",
            filetypes=[("Markdown files", "*.md"), ("All files", "*.*")],
        )
        if not path:
            return
        Path(path).write_text(self.state.brief_md(), encoding="utf-8")
        self._toast(f"✓ Saved {Path(path).name}")

    def _reset_edits(self) -> None:
        self.state.edits.clear()
        self._render_workspace()
        self._toast("Manual edits reset")

    # Tab 4: Live Accuracy Benchmark
    def _render_benchmark_tab(self) -> None:
        t = self.theme
        if self.bench_cache is None:
            self.bench_cache = evaluate_dataset()
        res = self.bench_cache

        scroll = ScrollableFrame(self.workspace, bg=t["bg"])
        scroll.pack(fill=tk.BOTH, expand=True)

        # KPI Strip
        kpis = tk.Frame(scroll.inner, bg=t["bg"])
        kpis.pack(fill=tk.X, pady=(0, 10))
        for i in range(4):
            kpis.columnconfigure(i, weight=1, uniform="k")

        hc = res["by_cat"].get("hinglish", {"ok": 0, "n": 1, "reqs": 0})
        hing_pct = hc["ok"] / hc["n"] * 100.0
        cards_data = [
            ("OVERALL (40 REQ / 480)", f"{res['accuracy']:.1f}%", f"{res['correct']}/{res['total']} · up from {BASELINE_BENCHMARK['overall']:.1f}%", t["c"]),
            ("ENGLISH (30 REQ / 360)", f"{res['eng_accuracy']:.1f}%", f"{res['eng_ok']}/{res['eng_n']} · up from {BASELINE_BENCHMARK['english']:.1f}%", t["btn"]),
            ("HINGLISH (10 REQ / 120)", f"{hing_pct:.1f}%", f"{hc['ok']}/{hc['n']} · up from {BASELINE_BENCHMARK['hinglish']:.1f}%", t["c"]),
            ("PROVENANCE CHECK", "0 invented" if res["prov_bad"] == 0 else f"{res['prov_bad']} bad", f"All quotes verbatim across {res['requests']} requests", t["c"] if res["prov_bad"] == 0 else t["m"]),
        ]
        for col, (lbl, big, sub, color) in enumerate(cards_data):
            c = Card(kpis, t, accent=color, padx=12, pady=10)
            c.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 5, 5 if col < 3 else 0))
            tk.Label(c.body, text=lbl, bg=t["panel"], fg=t["mute"], font=self.fonts["pill"]).pack(anchor="w")
            tk.Label(c.body, text=big, bg=t["panel"], fg=t["ink"], font=self.fonts["kpi"]).pack(anchor="w", pady=(2, 1))
            tk.Label(c.body, text=sub, bg=t["panel"], fg=t["mute"], font=self.fonts["pill"]).pack(anchor="w")

        # Bar chart + Confusion Matrix side by side
        mid = tk.Frame(scroll.inner, bg=t["bg"])
        mid.pack(fill=tk.X, pady=(0, 10))
        mid.columnconfigure(0, weight=3, uniform="m")
        mid.columnconfigure(1, weight=2, uniform="m")

        chart_card = Card(mid, t, padx=14, pady=12)
        chart_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        tk.Label(chart_card.body, text="Before vs. After Accuracy (%)", bg=t["panel"], fg=t["ink"], font=self.fonts["h2"]).pack(anchor="w", pady=(0, 6))
        rows = [
            ("Overall", BASELINE_BENCHMARK["overall"], res["accuracy"]),
            ("English (30)", BASELINE_BENCHMARK["english"], res["eng_accuracy"]),
            ("Hinglish (10)", BASELINE_BENCHMARK["hinglish"], hing_pct),
            ("Messy (10)", BASELINE_BENCHMARK["messy"], res["by_cat"]["messy"]["ok"] / res["by_cat"]["messy"]["n"] * 100.0),
            ("Detailed (10)", BASELINE_BENCHMARK["detailed"], res["by_cat"]["detailed"]["ok"] / res["by_cat"]["detailed"]["n"] * 100.0),
        ]
        AccuracyChart(chart_card.body, t, self.fonts, rows, width=520, height=220).pack(fill=tk.BOTH, expand=True)

        cm_card = Card(mid, t, padx=14, pady=12)
        cm_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        tk.Label(cm_card.body, text="Confusion Matrix", bg=t["panel"], fg=t["ink"], font=self.fonts["h2"]).pack(anchor="w", pady=(0, 4))
        tk.Label(cm_card.body, text="Rows = expected · Columns = predicted", bg=t["panel"], fg=t["mute"], font=self.fonts["small"]).pack(anchor="w", pady=(0, 10))

        tbl = tk.Frame(cm_card.body, bg=t["line"], padx=1, pady=1)
        tbl.pack(fill=tk.X)
        for ci in range(4):
            tbl.columnconfigure(ci, weight=1, uniform="cm")
        headers = ["", "Conf.", "Unc.", "Miss."]
        for c, h in enumerate(headers):
            tk.Label(
                tbl, text=h, bg=t["panel_alt"], fg=t["ink"], font=self.fonts["small_bold"],
                width=9, pady=7
            ).grid(row=0, column=c, sticky="nsew", padx=1, pady=1)
        for r, exp in enumerate(("confirmed", "unclear", "missing"), start=1):
            tk.Label(
                tbl, text=exp.capitalize(), bg=t["panel_alt"], fg=t["ink"],
                font=self.fonts["small_bold"], width=10, pady=8
            ).grid(row=r, column=0, sticky="nsew", padx=1, pady=1)
            for c, pred in enumerate(("confirmed", "unclear", "missing"), start=1):
                val = res["confusion"][exp][pred]
                diag = exp == pred
                bg = t["cbg"] if (diag and val > 0) else t["panel"]
                fg = t["c"] if (diag and val > 0) else (t["m"] if val > 0 else t["mute"])
                tk.Label(
                    tbl, text=str(val), bg=bg, fg=fg,
                    font=self.fonts["body_bold"] if diag else self.fonts["body"],
                    width=9, pady=8
                ).grid(row=r, column=c, sticky="nsew", padx=1, pady=1)

        tk.Label(
            cm_card.body,
            text="Note: After-fix scores are measured in-sample on tests/labelled.json (same 40 requests whose misses guided general pattern fixes).",
            bg=t["panel"], fg=t["mute"], font=self.fonts["pill"],
            wraplength=340, justify=tk.LEFT
        ).pack(anchor="w", pady=(12, 0))

        # Per-Decision Breakdown Strip
        dim_card = Card(scroll.inner, t, padx=14, pady=12)
        dim_card.pack(fill=tk.X, pady=(0, 8))
        tk.Label(dim_card.body, text="Per-Decision Accuracy (40 requests each)", bg=t["panel"], fg=t["ink"], font=self.fonts["h2"]).pack(anchor="w", pady=(0, 8))
        dg = tk.Frame(dim_card.body, bg=t["panel"])
        dg.pack(fill=tk.X)
        for i in range(4):
            dg.columnconfigure(i, weight=1, uniform="d")
        for idx, d in enumerate(CORE_DIMS):
            v = res["by_dim"][d]
            pct = v["ok"] / v["n"] * 100.0
            r, c = divmod(idx, 4)
            cell = tk.Frame(dg, bg=t["panel_alt"], padx=10, pady=7, highlightthickness=1, highlightbackground=t["line"])
            cell.grid(row=r, column=c, sticky="nsew", padx=3, pady=3)
            tk.Label(cell, text=D[d]["l"], bg=t["panel_alt"], fg=t["ink"], font=self.fonts["small_bold"]).pack(anchor="w")
            tk.Label(
                cell, text=f"{v['ok']}/{v['n']}  ({pct:.1f}%)",
                bg=t["panel_alt"], fg=t["c"] if pct == 100 else t["u"], font=self.fonts["pill"]
            ).pack(anchor="w", pady=(2, 0))


# ------------------------------------------------------------------ CLI mode
def print_cli_report(text: str) -> None:
    st = analyze(text)
    ok_q, tot_q = st.provenance()
    print(f"\nBriefReady — {st.project_type}  |  Readiness: {st.readiness()}%  ({st.verdict()})")
    print(f"Provenance: {ok_q}/{tot_q} quotes verbatim in input\n")
    for status in ("confirmed", "unclear", "missing"):
        items = [f for f in st.findings if f.status == status]
        if not items:
            continue
        icon = {"confirmed": "●", "unclear": "◐", "missing": "○"}[status]
        print(f"{icon} {status.upper()} ({len(items)})")
        for f in items:
            q = f' — “{f.quote}”' if f.quote else ""
            print(f"    - {f.label}{q}")
    if st.questions:
        print(f"\nOPEN QUESTIONS ({len(st.questions)})")
        for i, q in enumerate(st.questions, start=1):
            pri = "High" if q.w >= 4 else ("Med" if q.w >= 3 else "Low")
            print(f"  {i}. [{pri}] {q.text}")
    print("\n" + st.brief_md())


def print_benchmark() -> None:
    res = evaluate_dataset()
    print(f"BriefReady Python Benchmark — {res['requests']} requests, {res['total']} decisions")
    print(f"Overall:  {res['correct']}/{res['total']} ({res['accuracy']:.1f}%) [before: {BASELINE_BENCHMARK['overall']:.1f}%]")
    print(f"English:  {res['eng_ok']}/{res['eng_n']} ({res['eng_accuracy']:.1f}%) [before: {BASELINE_BENCHMARK['english']:.1f}%]")
    hc = res["by_cat"]["hinglish"]
    print(f"Hinglish: {hc['ok']}/{hc['n']} ({hc['ok']/hc['n']*100:.1f}%) [before: {BASELINE_BENCHMARK['hinglish']:.1f}%]")
    print(f"Provenance errors: {res['prov_bad']}")


def main() -> int:
    parser = argparse.ArgumentParser(description="BriefReady — pure-Python project brief analyzer")
    parser.add_argument("--cli", action="store_true", help="Run interactively in terminal")
    parser.add_argument("--sample", type=int, choices=range(len(SAMPLES)), help="Load sample index (0-3)")
    parser.add_argument("--file", type=Path, help="Analyze a client request from a text file")
    parser.add_argument("--benchmark", action="store_true", help="Print 40-request labelled accuracy report")
    args = parser.parse_args()

    if args.benchmark:
        print_benchmark()
        return 0
    if args.file:
        print_cli_report(args.file.read_text(encoding="utf-8"))
        return 0
    if args.cli:
        print("Paste a client request (finish with Ctrl+D / empty line + Enter):")
        lines = []
        try:
            while True:
                line = input()
                if not line and lines:
                    break
                lines.append(line)
        except EOFError:
            pass
        text = "\n".join(lines).strip()
        if not text:
            print("No text provided.")
            return 1
        print_cli_report(text)
        return 0
    if args.sample is not None and not _has_display():
        print_cli_report(SAMPLES[args.sample][1])
        return 0

    root = tk.Tk()
    BriefReadyApp(root, initial_sample=args.sample if args.sample is not None else 1)
    root.mainloop()
    return 0


def _has_display() -> bool:
    import os
    return bool(os.environ.get("DISPLAY") or sys.platform in ("win32", "darwin"))


if __name__ == "__main__":
    raise SystemExit(main())
