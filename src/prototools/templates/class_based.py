from prototools.menu import Menu


class App(Menu):
    def __init__(self) -> None:
        super().__init__()


if __name__ == "__main__":
    app = App()
    app.run()
