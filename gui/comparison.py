"""Dark themed algorithm comparison window."""
import tkinter as tk

BG = "#F3F7F7"
PANEL = "#FFFFFF"
GOLD = "#178C85"
TEXT = "#263B40"
MUTED = "#71858A"
ACCENTS = ["#279BB8", "#E58A69", "#78A99A"]


def compare_results(results):
    return [{"algorithm": r.get("algorithm", "Unknown"),
             "success": bool(r.get("success")),
             "execution_time": float(r.get("execution_time", 0.0)),
             "visited_squares": len(r.get("path", [])),
             "iterations": r.get("iterations", r.get("recursive_calls", 0)),
             "board_size": r.get("board_size")}
            for r in results]


def show_comparison(parent, rows):
    window = tk.Toplevel(parent)
    window.title("Knight's Tour | Algorithm Comparison")
    window.geometry("820x540")
    window.configure(bg=BG)
    window.transient(parent)

    tk.Label(window, text="ALGORITHM COMPARISON", bg=BG, fg=GOLD,
             font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=26, pady=(22, 2))
    tk.Label(window, text="Compare execution time, coverage and successful tours",
             bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", padx=28, pady=(0, 8))

    board_sizes = {row.get("board_size") for row in rows if row.get("board_size") is not None}
    if len(board_sizes) > 1:
        tk.Label(window,
                 text="Note: these runs use different board sizes, so execution times are not directly comparable.",
                 bg="#FFF0D8", fg="#8A5A18", font=("Segoe UI", 9, "bold"),
                 padx=10, pady=7, wraplength=760, justify="left").pack(fill="x", padx=24, pady=(0, 10))
    else:
        tk.Frame(window, bg=BG, height=8).pack()

    if not rows:
        tk.Label(window, text="Run an algorithm to collect comparison results.",
                 bg=PANEL, fg=TEXT, padx=20, pady=30).pack(fill="x", padx=24)
        return

    chart = tk.Canvas(window, bg=PANEL, height=275, highlightthickness=1,
                      highlightbackground="#D5E2E0")
    chart.pack(fill="both", expand=True, padx=24, pady=4)
    window.update_idletasks()
    w = max(650, chart.winfo_width())
    h = 275
    max_time = max((r["execution_time"] for r in rows), default=0) or 1
    chart.create_text(22, 18, text="EXECUTION TIME (SECONDS)", anchor="w",
                      fill=MUTED, font=("Segoe UI", 9, "bold"))
    slot = (w-60) / max(1, len(rows))
    for i, row in enumerate(rows):
        x = 30 + i*slot
        bar_h = max(4, (row["execution_time"] / max_time) * 145)
        chart.create_rectangle(x+22, 205-bar_h, x+slot-22, 205,
                               fill=ACCENTS[i % len(ACCENTS)], outline="")
        board_label = f' ({row["board_size"]}×{row["board_size"]})' if row.get("board_size") else ""
        chart.create_text(x+slot/2, 215, text=row["algorithm"] + board_label, fill=TEXT,
                          font=("Segoe UI", 9, "bold"), width=slot-8)
        chart.create_text(x+slot/2, 190-bar_h, text=f'{row["execution_time"]:.4f}s',
                          fill=GOLD, font=("Segoe UI", 9, "bold"))

    summary = tk.Frame(window, bg=BG)
    summary.pack(fill="x", padx=24, pady=14)
    for i, row in enumerate(rows):
        card = tk.Frame(summary, bg=PANEL, highlightbackground="#D5E2E0", highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=(0 if i == 0 else 8, 0))
        tk.Label(card, text=row["algorithm"], bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=(10, 4))
        board_text = (f'{row["board_size"]}×{row["board_size"]} board · ' if row.get("board_size") else "")
        tk.Label(card, text=board_text + f'{row["visited_squares"]} squares visited', bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=12)
        tk.Label(card, text="Complete tour" if row["success"] else "Partial tour",
                 bg=PANEL, fg="#269B78" if row["success"] else "#F0A35B",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(2, 10))

    tk.Label(window, text="For a fair comparison, use the same board size and repeat stochastic algorithms.",
             bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=27, pady=(0, 12))
    tk.Button(window, text="CLOSE", command=window.destroy, bg="#E5EFEE", fg=TEXT,
              activebackground="#D3E4E1", activeforeground=TEXT, relief="flat",
              font=("Segoe UI", 9, "bold"), padx=22, pady=8, cursor="hand2").pack(anchor="e", padx=25, pady=(0, 20))
