from time import sleep
from typing import TypedDict, cast

from prototools.colors import cyan, green, gruvbox, magenta, yellow
from prototools.core import progressbar
from prototools.databases import ProtoDB
from prototools.keyboard import Keyboard
from prototools.menu import Menu
from prototools.utils import text_align, textbox


class Song(TypedDict):
    title: str
    artist: str
    duration: float


def play(now: str, duration: float, *, width: int = 56, fps: int = 10) -> None:
    print(text_align("Now playing ...", fg=cyan, bg=magenta, width=width))
    print(textbox(now, light=False, fg=cyan, bg=magenta, width=width, ml=1))
    with Keyboard.ignore_input():
        for _ in progressbar(
            range(round(duration * fps)),
            width=width - 11,
            units=False,
            spinner_color=gruvbox.bright.yellow,
            fg=gruvbox.yellow,
            bg=gruvbox.normal.yellow,
        ):
            sleep(1 / fps)


def main() -> None:
    db = ProtoDB("./examples/tutorials/data/songs.pdb", mode="list")
    songs = cast(list[Song], db.get_list())
    menu = Menu(
        title=yellow("Jukebox"),
        subtitle=yellow("Simple CLI Jukebox"),
        color=magenta,
        border="double",
        prologue=yellow("Available Tracks:"),
        epilogue=yellow("Use j/k to navigate - Enter to play."),
    )
    for song in songs:
        now, duration = f"{song['title']} - {song['artist']}", song["duration"]
        label = f"{green(f'[{duration:.2f} s]')} {cyan(now)}"
        menu.add_item((label, play, (now, duration)))
    menu.run()


if __name__ == "__main__":
    main()
