from prototools.colors import red
from prototools.tui import Figure, ScreenCanvas


class Caracter(Figure):
    def get_pos(self) -> list[tuple[int, int]]:
        return [(self.x, self.y)]


class App(ScreenCanvas):
    def __init__(self) -> None:
        super().__init__()
        self.width = 20
        self.height = 10
        self.add_figures([Caracter(0, 0, lambda x: red("\u22c5") if x else " ")])

    def run(self):
        self.move(self.figures[0])


if __name__ == "__main__":
    app = App()
    app.run()
