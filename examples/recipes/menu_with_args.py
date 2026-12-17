from prototools.menu import Menu


def user(user_id: int, verbose: bool = False) -> str:
    return f"User {user_id}, verbose={verbose}"


def transactions() -> str:
    return "Transactions selected"


def main():
    settings = Menu(title="Settings", items=[("Transactions", transactions)])
    menu = Menu(
        title="Accounts",
        items=[
            ("Accounts", lambda: print("Accounts selected")),
            ("User", user, (42,)),
            ("User (passing args)", user, (42,), {"verbose": True}),
        ],
    )
    menu.add_submenu("Settings", settings)
    menu.run()


if __name__ == "__main__":
    main()
