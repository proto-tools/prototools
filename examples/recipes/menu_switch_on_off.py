from prototools.menu import FunctionItem, Menu

menu = Menu(title="Switch (on/off)")
menu.add_item(FunctionItem("Turn On", lambda: "on"))
menu.add_item(FunctionItem("Turn Off", lambda: "off"))
state = menu.run()

print(f"Last state: {state}")
