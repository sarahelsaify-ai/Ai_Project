"""Game-style Tkinter interface for the Knight's Tour project.

The algorithms run in a worker thread. Their returned paths are animated on the
board in the main Tkinter thread, keeping the interface responsive.
"""
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from algorithms.backtracking import run_backtracking
from algorithms.genetic_algorithm import genetic_algorithm
from algorithms.memetic_algorithm import memetic_algorithm
from core.utils import is_valid_tour
from gui.comparison import compare_results, show_comparison
from gui.visualization import BoardView

BG = "#F3F7F7"
PANEL = "#FFFFFF"
PANEL_2 = "#EAF2F1"
GOLD = "#178C85"
TEXT = "#263B40"
MUTED = "#71858A"
BLUE = "#279BB8"
GREEN = "#269B78"


class KnightTourApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Knight's Tour | Puzzle Solver")
        self.root.geometry("1280x820")
        self.root.minsize(1050, 720)
        self.root.configure(bg=BG)
        self.results = {}
        self.animation_after = None
        self.worker_running = False
        self.current_result = None
        self._configure_styles()
        self._build()
        self._draw_empty_board()

    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Dark.TCombobox", fieldbackground=PANEL_2, background=PANEL_2,
                        foreground=TEXT, arrowcolor=GOLD, bordercolor="#C8D9D7")
        style.map("Dark.TCombobox", fieldbackground=[("readonly", PANEL_2)],
                  foreground=[("readonly", TEXT)])

    def _button(self, parent, text, command, primary=False, width=None):
        bg = "#178C85" if primary else "#E5EFEE"
        active = "#11766F" if primary else "#D3E4E1"
        button = tk.Button(parent, text=text, command=command, bg=bg, fg="#FFFFFF" if primary else TEXT,
                           activebackground=active, activeforeground="#FFFFFF" if primary else TEXT,
                           relief="flat", bd=0, font=("Segoe UI", 10, "bold"),
                           padx=17, pady=10, cursor="hand2", width=width)
        return button

    def _build(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=24, pady=(18, 12))
        brand = tk.Frame(header, bg=BG)
        brand.pack(side="left")
        tk.Label(brand, text="♞", bg=BG, fg=GOLD,
                 font=("Segoe UI Symbol", 34, "bold")).pack(side="left", padx=(0, 12))
        title_box = tk.Frame(brand, bg=BG)
        title_box.pack(side="left")
        tk.Label(title_box, text="KNIGHT'S TOUR", bg=BG, fg=GOLD,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(title_box, text="PUZZLE SOLVER  •  BACKTRACKING  •  GENETIC  •  MEMETIC",
                 bg=BG, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(1, 0))
        self.header_status = tk.Label(header, text="READY TO PLAY", bg="#DDF1E9", fg=GREEN,
                                      font=("Segoe UI", 9, "bold"), padx=14, pady=8)
        self.header_status.pack(side="right", pady=8)

        # Settings strip.
        settings = tk.Frame(self.root, bg=PANEL, highlightbackground="#D5E2E0", highlightthickness=1)
        settings.pack(fill="x", padx=24, pady=(0, 16))
        tk.Label(settings, text="BOARD SIZE", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=0, padx=(16, 7), pady=(11, 4), sticky="w")
        self.size_var = tk.IntVar(value=5)
        size_box = ttk.Spinbox(settings, from_=1, to=12, textvariable=self.size_var, width=5,
                               font=("Segoe UI", 10), state="readonly")
        size_box.grid(row=1, column=0, padx=(16, 18), pady=(0, 12), sticky="w")
        tk.Label(settings, text="SOLVING ALGORITHM", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=1, padx=7, pady=(11, 4), sticky="w")
        self.algorithm_var = tk.StringVar(value="Backtracking")
        self.algorithm_box = ttk.Combobox(settings, textvariable=self.algorithm_var, state="readonly",
                                          values=["Backtracking", "Genetic Algorithm", "Memetic Algorithm", "Compare all"],
                                          width=23, style="Dark.TCombobox", font=("Segoe UI", 10))
        self.algorithm_box.grid(row=1, column=1, padx=7, pady=(0, 12), sticky="w")
        self.solve_button = self._button(settings, "▶  SOLVE TOUR", self.solve, primary=True)
        self.solve_button.grid(row=1, column=2, padx=(18, 8), pady=(0, 12))
        self._button(settings, "↻  RESET", self.clear).grid(row=1, column=3, padx=8, pady=(0, 12))
        self._button(settings, "▥  COMPARE", self.show_saved_comparison).grid(row=1, column=4, padx=8, pady=(0, 12))
        settings.grid_columnconfigure(5, weight=1)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        board_panel = tk.Frame(body, bg=PANEL, highlightbackground="#D5E2E0", highlightthickness=1)
        board_panel.pack(side="left", fill="both", expand=True, padx=(0, 14))
        board_head = tk.Frame(board_panel, bg=PANEL)
        board_head.pack(fill="x", padx=18, pady=(14, 4))
        tk.Label(board_head, text="THE GAME BOARD", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        self.progress_label = tk.Label(board_head, text="0% COMPLETE", bg=PANEL, fg=BLUE,
                                        font=("Segoe UI", 9, "bold"))
        self.progress_label.pack(side="right")
        self.board_view = BoardView(board_panel, bg=PANEL)
        self.board_view.pack(fill="both", expand=True, padx=12, pady=(2, 14))

        side = tk.Frame(body, bg=BG, width=300)
        side.pack(side="right", fill="y")
        side.pack_propagate(False)
        self._build_stat_card(side)
        self._build_result_card(side)
        self._build_info_card(side)

        footer = tk.Frame(self.root, bg="#E6EFEE", height=34)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        self.status_var = tk.StringVar(value="Choose your board and algorithm, then solve the tour.")
        tk.Label(footer, textvariable=self.status_var, bg="#E6EFEE", fg=MUTED,
                 font=("Segoe UI", 9), anchor="w").pack(fill="both", padx=25)

    def _build_stat_card(self, parent):
        card = tk.Frame(parent, bg=PANEL, highlightbackground="#D5E2E0", highlightthickness=1)
        card.pack(fill="x", pady=(0, 12))
        tk.Label(card, text="LIVE GAME STATS", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=(13, 9))
        row = tk.Frame(card, bg=PANEL)
        row.pack(fill="x", padx=14, pady=(0, 13))
        self.time_value = self._stat(row, "EXECUTION TIME", "—")
        self.moves_value = self._stat(row, "SQUARES VISITED", "0 / 25")

    def _stat(self, parent, label, value):
        box = tk.Frame(parent, bg=PANEL_2, padx=10, pady=9)
        box.pack(side="left", fill="both", expand=True, padx=3)
        tk.Label(box, text=label, bg=PANEL_2, fg=MUTED,
                 font=("Segoe UI", 7, "bold")).pack(anchor="w")
        value_label = tk.Label(box, text=value, bg=PANEL_2, fg=TEXT,
                                font=("Segoe UI", 12, "bold"))
        value_label.pack(anchor="w", pady=(4, 0))
        return value_label

    def _build_result_card(self, parent):
        card = tk.Frame(parent, bg=PANEL, highlightbackground="#D5E2E0", highlightthickness=1)
        card.pack(fill="both", expand=True, pady=(0, 12))
        tk.Label(card, text="TOUR RESULTS", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=(13, 8))
        self.result_status = tk.Label(card, text="Waiting for a solution", bg=PANEL, fg=MUTED,
                                      font=("Segoe UI", 10, "bold"), wraplength=245, justify="left")
        self.result_status.pack(anchor="w", padx=15, pady=(0, 8))
        self.details = tk.Text(card, height=12, bg="#F4F8F7", fg=TEXT, insertbackground=TEXT,
                               relief="flat", bd=0, wrap="word", font=("Consolas", 9),
                               padx=11, pady=10, state="disabled")
        self.details.pack(fill="both", expand=True, padx=12, pady=(0, 13))

    def _build_info_card(self, parent):
        card = tk.Frame(parent, bg=PANEL, highlightbackground="#D5E2E0", highlightthickness=1)
        card.pack(fill="x")
        tk.Label(card, text="HOW TO PLAY", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=(12, 5))
        tk.Label(card, text="The knight must visit every square exactly once. Choose an algorithm and watch its tour unfold.",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 9), wraplength=255,
                 justify="left").pack(anchor="w", padx=15, pady=(0, 13))

    def _draw_empty_board(self):
        self.root.update_idletasks()
        self.board_view.draw(int(self.size_var.get()), [])

    def solve(self):
        if self.worker_running:
            return
        try:
            n = int(self.size_var.get())
            if not 1 <= n <= 12:
                raise ValueError("Choose a board size between 1 and 12.")
        except (ValueError, tk.TclError) as exc:
            messagebox.showerror("Invalid board size", str(exc))
            return

        choice = self.algorithm_var.get()
        names = ["Backtracking", "Genetic Algorithm", "Memetic Algorithm"] if choice == "Compare all" else [choice]
        if "Backtracking" in names and n > 6:
            if not messagebox.askyesno("Backtracking warning", "Backtracking can take a long time on larger boards. Continue?"):
                if len(names) == 1:
                    return
                names.remove("Backtracking")
        if not names:
            return

        self.worker_running = True
        self.solve_button.configure(state="disabled", text="RUNNING…")
        self.header_status.configure(text="SOLVING", fg=GOLD, bg="#FFF0D8")
        self.status_var.set("Algorithm is running. The interface will remain responsive.")
        self.result_status.configure(text="Searching for a complete tour…", fg=BLUE)
        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("1.0", "Please wait while the algorithm searches…")
        self.details.configure(state="disabled")
        self.progress_label.configure(text="SEARCHING…")
        self.board_view.draw(n, [])

        def worker():
            outputs = []
            error = None
            try:
                for name in names:
                    if name == "Backtracking":
                        result = run_backtracking(n)
                    elif name == "Genetic Algorithm":
                        result = genetic_algorithm(n, population_size=50, generations=180)
                    else:
                        result = memetic_algorithm(n, population_size=50, generations=180)
                    result["board_size"] = n
                    outputs.append(result)
            except Exception as exc:  # deliver worker errors safely to Tk
                error = str(exc)
            self.root.after(0, lambda: self._finish_worker(n, choice, outputs, error))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_worker(self, n, choice, outputs, error):
        self.worker_running = False
        self.solve_button.configure(state="normal", text="▶  SOLVE TOUR")
        if error:
            self.header_status.configure(text="ERROR", fg="#C75B51", bg="#FCE6E3")
            self.status_var.set("The solver returned an error.")
            messagebox.showerror("Solver error", error)
            return
        if not outputs:
            self.status_var.set("No algorithm was run.")
            return
        for result in outputs:
            self.results[(n, result["algorithm"])] = result
        best = max(outputs, key=lambda r: (r["success"], len(r["path"])))
        self.current_result = best
        self._animate_result(n, best["path"], outputs, choice)

    def _animate_result(self, n, path, outputs, choice):
        """Reveal the route while gliding the knight smoothly between square centres."""
        import time

        if self.animation_after:
            self.root.after_cancel(self.animation_after)
            self.animation_after = None

        total = len(path)
        self.board_view.draw(n, path, visible_steps=1 if total else 0,
                             knight_position=path[0] if total else None)
        self.time_value.configure(text=f'{max(r["execution_time"] for r in outputs):.4f}s')
        self.moves_value.configure(text=f'{1 if total else 0} / {n*n}')
        self.progress_label.configure(text=f"{int((1 if total else 0)/(n*n)*100)}% COMPLETE")

        if total <= 1:
            self._show_final_results(n, outputs, choice, path)
            return

        # Each knight move takes about 190 ms and is redrawn at ~60 frames/second.
        # Smoothstep easing removes the abrupt start/stop feeling of square-by-square jumps.
        move_duration = 190
        frame_interval = 16
        segment = 1
        segment_started = time.perf_counter()

        def animate_frame():
            nonlocal segment, segment_started
            if segment >= total:
                self.board_view.draw(n, path, visible_steps=total)
                self.moves_value.configure(text=f"{total} / {n*n}")
                self.progress_label.configure(text=f"{int(total/(n*n)*100)}% COMPLETE")
                self._show_final_results(n, outputs, choice, path)
                return

            elapsed_ms = (time.perf_counter() - segment_started) * 1000
            raw = min(1.0, elapsed_ms / move_duration)
            eased = raw * raw * (3.0 - 2.0 * raw)

            r0, c0 = path[segment - 1]
            r1, c1 = path[segment]
            row = r0 + (r1 - r0) * eased
            col = c0 + (c1 - c0) * eased

            # Keep the already completed route visible while the knight glides.
            self.board_view.move_knight(row, col)
            progress = segment - 1 + eased
            self.moves_value.configure(text=f"{min(total, int(progress + 1))} / {n*n}")
            self.progress_label.configure(
                text=f"{int(min(total, progress + 1)/(n*n)*100)}% COMPLETE"
            )

            if raw >= 1.0:
                segment += 1
                segment_started = time.perf_counter()
                self.board_view.draw(n, path, visible_steps=segment,
                                     knight_position=path[segment - 1])
                self.moves_value.configure(text=f"{segment} / {n*n}")
                self.progress_label.configure(text=f"{int(segment/(n*n)*100)}% COMPLETE")

            self.animation_after = self.root.after(frame_interval, animate_frame)

        animate_frame()

    def _show_final_results(self, n, outputs, choice, path):
        self.animation_after = None
        best = max(outputs, key=lambda r: (r["success"], len(r["path"])))
        valid = is_valid_tour(path, n)
        success = bool(best["success"] and valid)
        self.header_status.configure(text="TOUR COMPLETED" if success else "PARTIAL TOUR",
                                     fg=GREEN if success else "#F0A35B",
                                     bg="#DDF1E9" if success else "#FFF0D8")
        self.result_status.configure(text="Congratulations! Complete tour found." if success else "Best partial path found.",
                                     fg=GREEN if success else "#F0A35B")
        lines = []
        for result in outputs:
            lines.extend([
                result["algorithm"].upper(),
                f'Status: {"SUCCESS" if result["success"] else "PARTIAL"}',
                f'Squares: {len(result["path"])} / {n*n}',
                f'Time: {result["execution_time"]:.6f} sec',
                f'Iterations: {result.get("iterations", result.get("recursive_calls", 0))}',
                f'Valid tour: {is_valid_tour(result["path"], n)}',
                "─" * 27
            ])
        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("1.0", "\n".join(lines))
        self.details.configure(state="disabled")
        self.status_var.set("Tour animation finished. Use Compare to review saved algorithm runs.")
        if choice == "Compare all":
            show_comparison(self.root, compare_results(outputs))

    def show_saved_comparison(self):
        rows = compare_results(list(self.results.values()))
        if not rows:
            messagebox.showinfo("No saved runs", "Solve at least one board before comparing algorithms.")
            return
        show_comparison(self.root, rows)

    def clear(self):
        if self.worker_running:
            messagebox.showinfo("Solver is running", "Wait for the current run to finish before resetting the board.")
            return
        if self.animation_after:
            self.root.after_cancel(self.animation_after)
            self.animation_after = None
        n = int(self.size_var.get())
        self.board_view.draw(n, [])
        self.time_value.configure(text="—")
        self.moves_value.configure(text=f"0 / {n*n}")
        self.progress_label.configure(text="0% COMPLETE")
        self.result_status.configure(text="Waiting for a solution", fg=MUTED)
        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.configure(state="disabled")
        self.header_status.configure(text="READY TO PLAY", fg=GREEN, bg="#DDF1E9")
        self.status_var.set("Board reset. Choose an algorithm and solve again.")


def launch():
    root = tk.Tk()
    KnightTourApp(root)
    root.mainloop()
