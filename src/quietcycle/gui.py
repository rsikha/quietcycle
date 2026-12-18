"""Desktop focus timer with a configurable daily accomplishment goal."""

from __future__ import annotations

import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk
from typing import Any

from .goal import completed_sessions_today, goal_message
from .history import DEFAULT_HISTORY, load_history, save_history


class QuietCycleApp:
    """A compact Tkinter interface for focus sessions and daily progress."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("QuietCycle")
        self.root.geometry("520x600")
        self.root.minsize(460, 520)
        self.root.configure(bg="#f5f2ec")
        self.history_path = DEFAULT_HISTORY
        self.sessions: list[dict[str, Any]] = []
        self.remaining = 25 * 60
        self.deadline: float | None = None
        self.after_id: str | None = None
        self.running = False
        self._configure_style()
        self._build_ui()
        self._refresh_goal()

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background="#f5f2ec")
        style.configure(
            "TLabel", background="#f5f2ec", foreground="#28332f", font=("TkDefaultFont", 11)
        )
        style.configure("Title.TLabel", font=("TkDefaultFont", 23, "bold"), foreground="#253c35")
        style.configure("Sub.TLabel", foreground="#68756e")
        style.configure("Clock.TLabel", font=("TkDefaultFont", 52, "bold"), foreground="#253c35")
        style.configure("Goal.TLabel", font=("TkDefaultFont", 12, "bold"), foreground="#253c35")
        style.configure("TButton", font=("TkDefaultFont", 11), padding=(14, 9))
        style.configure("Accent.TButton", background="#d66b4d", foreground="white")
        style.map("Accent.TButton", background=[("active", "#bd583d")])
        style.configure(
            "Horizontal.TProgressbar", troughcolor="#e2ddd3", background="#5c987b", thickness=12
        )

    def _build_ui(self) -> None:
        container = ttk.Frame(self.root, padding=(30, 24))
        container.pack(fill="both", expand=True)
        ttk.Label(container, text="Make room for focus", style="Title.TLabel").pack(anchor="w")
        ttk.Label(container, text="Small, intentional sessions add up.", style="Sub.TLabel").pack(
            anchor="w", pady=(4, 20)
        )

        goal_card = ttk.Frame(container, padding=(18, 15))
        goal_card.pack(fill="x", pady=(0, 20))
        top = ttk.Frame(goal_card)
        top.pack(fill="x")
        ttk.Label(top, text="TODAY'S FOCUS GOAL", style="Sub.TLabel").pack(side="left")
        self.goal_var = tk.IntVar(value=8)
        ttk.Label(top, text="Target sessions").pack(side="right", padx=(0, 8))
        goal_picker = ttk.Spinbox(
            top, from_=1, to=24, width=4, textvariable=self.goal_var, command=self._refresh_goal
        )
        goal_picker.pack(side="right")
        goal_picker.bind("<KeyRelease>", lambda _event: self._refresh_goal())
        self.progress = ttk.Progressbar(goal_card, maximum=8, mode="determinate")
        self.progress.pack(fill="x", pady=(12, 8))
        self.progress_var = tk.StringVar()
        ttk.Label(goal_card, textvariable=self.progress_var, style="Goal.TLabel").pack(anchor="w")
        self.encouragement_var = tk.StringVar()
        ttk.Label(goal_card, textvariable=self.encouragement_var, wraplength=410).pack(
            anchor="w", pady=(5, 0)
        )

        ttk.Label(container, text="WHAT ARE YOU WORKING ON?", style="Sub.TLabel").pack(anchor="w")
        self.task_var = tk.StringVar()
        task_entry = ttk.Entry(container, textvariable=self.task_var, font=("TkDefaultFont", 12))
        task_entry.pack(fill="x", ipady=7, pady=(7, 17))
        task_entry.insert(0, "My next important task")
        self.clock_var = tk.StringVar(value="25:00")
        ttk.Label(container, textvariable=self.clock_var, style="Clock.TLabel").pack(pady=(0, 12))
        controls = ttk.Frame(container)
        controls.pack()
        self.start_button = ttk.Button(
            controls, text="Start focus", style="Accent.TButton", command=self.start
        )
        self.start_button.pack(side="left", padx=5)
        ttk.Button(controls, text="Reset", command=self.reset).pack(side="left", padx=5)
        ttk.Label(
            container,
            text="A completed 25-minute focus session counts toward your daily goal.",
            style="Sub.TLabel",
            wraplength=440,
            justify="center",
        ).pack(pady=(22, 0))

    def _refresh_goal(self) -> None:
        try:
            target = max(1, min(24, int(self.goal_var.get())))
        except (ValueError, tk.TclError):
            target = 8
        self.goal_var.set(target)
        try:
            self.sessions = load_history(self.history_path)
        except RuntimeError as exc:
            messagebox.showerror("History error", str(exc), parent=self.root)
            self.sessions = []
        completed = completed_sessions_today(self.sessions)
        self.progress.configure(maximum=target, value=min(completed, target))
        self.progress_var.set(
            f"{min(completed, target)} / {target} sessions  ·  {completed * 25} focus minutes"
        )
        self.encouragement_var.set(goal_message(completed, target))

    def start(self) -> None:
        if self.running:
            self._pause()
            return
        self.running = True
        self.start_button.configure(text="Pause")
        self.deadline = __import__("time").monotonic() + self.remaining
        self._tick()

    def _pause(self) -> None:
        if self.deadline is not None:
            self.remaining = max(0, round(self.deadline - __import__("time").monotonic()))
        self.running = False
        self.deadline = None
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.start_button.configure(text="Resume focus")
        self._show_time()

    def reset(self) -> None:
        self._pause()
        self.remaining = 25 * 60
        self._show_time()
        self.start_button.configure(text="Start focus")

    def _tick(self) -> None:
        if not self.running or self.deadline is None:
            return
        import time

        self.remaining = max(0, round(self.deadline - time.monotonic()))
        self._show_time()
        if self.remaining == 0:
            self._complete_session()
        else:
            self.after_id = self.root.after(250, self._tick)

    def _show_time(self) -> None:
        self.clock_var.set(f"{self.remaining // 60:02d}:{self.remaining % 60:02d}")

    def _complete_session(self) -> None:
        self.running = False
        self.deadline = None
        self.after_id = None
        self.start_button.configure(text="Start focus")
        task = self.task_var.get().strip() or "Untitled task"
        now = datetime.now().astimezone().isoformat(timespec="seconds")
        self.sessions.append(
            {
                "task": task,
                "started_at": datetime.fromtimestamp(__import__("time").monotonic() - 25 * 60)
                .astimezone()
                .isoformat(timespec="seconds"),
                "completed_at": now,
                "duration_minutes": 25,
            }
        )
        try:
            save_history(self.history_path, self.sessions)
        except RuntimeError as exc:
            messagebox.showerror("Could not save session", str(exc), parent=self.root)
        self.remaining = 25 * 60
        self._show_time()
        self._refresh_goal()
        messagebox.showinfo(
            "Focus session complete",
            "You showed up for your task. Take a moment to appreciate that progress!",
            parent=self.root,
        )


def main() -> None:
    root = tk.Tk()
    QuietCycleApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
