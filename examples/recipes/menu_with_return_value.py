from prototools.menu import Menu


def greet() -> str:
    return f"Hello, {input('Enter your name: ')}!"


def main():
    menu = Menu(title="Demo")
    menu.add_item(("Say hello", greet))
    result = menu.run()
    print(f"Return value: {result}")


if __name__ == "__main__":
    main()
