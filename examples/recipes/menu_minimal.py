from prototools.menu import Menu

menu = Menu(
    title="Minimal",
    items=(("Say hello", lambda: print("Hello, World!")),),
)
menu.run()
