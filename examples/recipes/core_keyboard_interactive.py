from prototools.colors import cyan
from prototools.keyboard import Keyboard, move_position
from prototools.utils import clear_current_line, clear_screen, cursor_up, text_align

OPTIONS = [
    "Launch Application",
    "System Settings",
    "View Statistics",
    "Manage Files",
    "Exit",
]


def main() -> None:
    clear_screen()
    print(text_align("Menu", align="center"))
    print()
    print("  Use ↑/↓ or 'k'/'j' to navigate.")
    print("  Press ENTER to select or ESC/'q' to quit.\n")
    position = 0
    while True:
        for index, option in enumerate(OPTIONS):
            clear_current_line()
            if index == position:
                print(f"> {cyan(option)}")
            else:
                print(f"  {option}")
        event = Keyboard.read_action()
        if event in ("ESC", "q"):
            print("\nExiting interactive menu...")
            break
        if event == "ENTER":
            selected = OPTIONS[position]
            print(f"\nSelected option: {selected}")
            break
        position = move_position(position, len(OPTIONS), event)
        cursor_up(len(OPTIONS))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
