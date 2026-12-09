"""Board representation and path bookkeeping for the Knight's Tour."""
class KnightBoard:
    def __init__(self, n: int):
        if not isinstance(n, int) or isinstance(n, bool) or n < 1:
            raise ValueError("Board size n must be a positive integer.")
        self.n = n
        self.board = [[0 for _ in range(n)] for _ in range(n)]
        self.path = []

    def is_inside_board(self, row, col):
        return 0 <= row < self.n and 0 <= col < self.n

    def is_visited(self, row, col):
        return self.board[row][col] == 1 if self.is_inside_board(row, col) else False

    def is_tour_complete(self):
        return len(self.path) == self.n * self.n

    def visit_square(self, row, col):
        if not self.is_inside_board(row, col):
            raise ValueError("Square is outside the board.")
        if self.is_visited(row, col):
            raise ValueError("Square has already been visited.")
        self.board[row][col] = 1
        self.path.append((row, col))

    def unvisit_square(self, row, col):
        if not self.path or self.path[-1] != (row, col):
            raise ValueError("Only the most recently visited square can be removed.")
        self.path.pop()
        self.board[row][col] = 0

    def reset_board(self):
        self.board = [[0 for _ in range(self.n)] for _ in range(self.n)]
        self.path = []

    def numbered_board(self):
        result = [[0 for _ in range(self.n)] for _ in range(self.n)]
        for step, (row, col) in enumerate(self.path, start=1):
            result[row][col] = step
        return result

    def display_board(self):
        for row in self.numbered_board():
            print(" ".join(f"{value:3}" for value in row))
        print("Path:", self.path)
