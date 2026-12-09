"""Light, polished chessboard renderer with smooth knight positioning."""
import tkinter as tk

COLORS = {
    "light": "#F4E8D5",
    "dark": "#AFCFC8",
    "grid": "#789A94",
    "blue": "#36A6C7",
    "blue_soft": "#DDF1F2",
    "gold": "#178C85",
    "text": "#263B40",
    "muted": "#71858A",
    "start": "#E58A69",
    "finish": "#178C85",
}


class BoardView(tk.Canvas):
    """Draw a board, numbered route, legal-move hints and a smoothly positioned knight."""

    def __init__(self, master, cell_size=72, **kwargs):
        super().__init__(master, highlightthickness=0, bd=0, **kwargs)
        self.cell_size = cell_size
        self.n = 0
        self.path = []
        self.visible_steps = 0
        self.show_possible = True
        self.current = None
        self._redraw_pending = False
        self._geometry = None
        self._knight_position = None
        self._knight_items = ()
        self.bind("<Configure>", self._on_resize)

    def _on_resize(self, _event=None):
        if self.n and not self._redraw_pending:
            self._redraw_pending = True
            self.after_idle(self._redraw_after_resize)

    def _redraw_after_resize(self):
        self._redraw_pending = False
        if self.n:
            self.draw(self.n, self.path, self.visible_steps, self.show_possible,
                      knight_position=self._knight_position)

    def draw(self, n, path=None, visible_steps=None, show_possible=True,
             knight_position=None):
        self.n = n
        self.path = list(path or [])
        self.visible_steps = len(self.path) if visible_steps is None else max(
            0, min(visible_steps, len(self.path))
        )
        self.show_possible = show_possible
        self.delete("all")
        if not n:
            return

        width = max(260, self.winfo_width())
        height = max(260, self.winfo_height())
        board_size = min(width, height) - 34
        cell = max(22, board_size / n)
        board_size = cell * n
        x0 = (width - board_size) / 2
        y0 = (height - board_size) / 2
        self._geometry = (x0, y0, cell)

        # Soft shadow and clean teal frame.
        self.create_rectangle(x0-11, y0-11, x0+board_size+11, y0+board_size+11,
                              fill="#DDE7E6", outline="#178C85", width=2)
        self.create_rectangle(x0-6, y0-6, x0+board_size+6, y0+board_size+6,
                              fill="#FFFFFF", outline="#A8C2BE", width=2)

        shown_path = self.path[:self.visible_steps]
        step_map = {square: i + 1 for i, square in enumerate(shown_path)}
        current = shown_path[-1] if shown_path else (self.path[0] if self.path else None)
        self.current = current

        for r in range(n):
            for c in range(n):
                x1, y1 = x0 + c*cell, y0 + r*cell
                x2, y2 = x1 + cell, y1 + cell
                fill = COLORS["light"] if (r+c) % 2 == 0 else COLORS["dark"]
                self.create_rectangle(x1, y1, x2, y2, fill=fill,
                                      outline=COLORS["grid"], width=1)
                if (r, c) in step_map:
                    self.create_text(x1+cell*.13, y1+cell*.12,
                                     text=str(step_map[(r, c)]),
                                     fill="#30484A",
                                     font=("Segoe UI", max(8, int(cell*.15)), "bold"),
                                     anchor="nw")

        centers = [(x0+c*cell+cell/2, y0+r*cell+cell/2) for r, c in shown_path]
        for a, b in zip(centers, centers[1:]):
            self.create_line(*a, *b, fill="#278CA0",
                             width=max(2, int(cell*.045)),
                             arrow=tk.LAST, arrowshape=(10, 12, 5),
                             smooth=True, capstyle=tk.ROUND)

        # Only show move hints while the knight is stationary.
        if self.show_possible and current and knight_position is None:
            r, c = current
            moves = ((-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1))
            for dr, dc in moves:
                nr, nc = r+dr, c+dc
                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in shown_path:
                    cx, cy = x0+nc*cell+cell/2, y0+nr*cell+cell/2
                    radius = cell*.105
                    self.create_oval(cx-radius, cy-radius, cx+radius, cy+radius,
                                     fill="#36A6C7", outline="#FFFFFF", width=2)

        if shown_path:
            sr, sc = shown_path[0]
            sx, sy = x0+sc*cell+cell/2, y0+sr*cell+cell/2
            self.create_oval(sx-cell*.39, sy-cell*.39, sx+cell*.39, sy+cell*.39,
                             outline=COLORS["start"], width=3)

        if knight_position is not None:
            self._knight_position = tuple(knight_position)
        elif current is not None:
            self._knight_position = tuple(current)
        else:
            self._knight_position = None

        self._knight_items = ()
        if self._knight_position is not None:
            kr, kc = self._knight_position
            cx, cy = x0+kc*cell+cell/2, y0+kr*cell+cell/2
            ring = self.create_oval(cx-cell*.43, cy-cell*.43, cx+cell*.43, cy+cell*.43,
                                    outline=COLORS["gold"], width=3)
            # Keep the knight as persistent Canvas items so animation frames
            # only move these items instead of rebuilding the entire board.
            highlight = self.create_text(cx+1, cy+2, text="♞", fill="#FFFFFF",
                                         font=("Segoe UI Symbol", max(22, int(cell*.66)), "bold"))
            glyph = self.create_text(cx, cy, text="♞", fill="#176D68",
                                     font=("Segoe UI Symbol", max(22, int(cell*.66)), "bold"))
            self._knight_items = (ring, highlight, glyph)

        if len(shown_path) == n*n:
            self.create_text(x0+board_size/2, y0-22, text="TOUR COMPLETED",
                             fill=COLORS["gold"], font=("Segoe UI", 11, "bold"))

    def move_knight(self, row, col):
        """Move the existing knight drawing without redrawing the board."""
        if not self._geometry or not self._knight_items:
            return
        x0, y0, cell = self._geometry
        cx = x0 + col * cell + cell / 2
        cy = y0 + row * cell + cell / 2
        radius = cell * .43
        ring, highlight, glyph = self._knight_items
        self.coords(ring, cx-radius, cy-radius, cx+radius, cy+radius)
        self.coords(highlight, cx+1, cy+2)
        self.coords(glyph, cx, cy)
        self._knight_position = (row, col)
