import os
from typing import Final

if os.name == "nt":
    try:
        import ctypes
        import ctypes.wintypes
    except (ImportError, AttributeError):
        ctypes = None
else:
    ctypes = None

SHIFT_CHARACTERS: Final[frozenset[str]] = frozenset('~!@#$%^&*()_+{}|:"<>?')
KEYEVENTF_KEYDOWN: Final[int] = 0x0000
KEYEVENTF_KEYUP: Final[int] = 0x0002

# fmt: off
KEY_NAMES: list[str] = [
    "\t", "\n", "\r", " ", "!", '"', "#", "$", "%", "&", "'", "(", ")", "*",
    "+", ",", "-", ".", "/", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
    ":", ";", "<", "=", ">", "?", "@", "[", "\\", "]", "^", "_", "`",
    "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o",
    "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z",
    "{", "|", "}", "~",
    "accept", "add", "alt", "altleft", "altright", "apps", "backspace",
    "browserback", "browserfavorites", "browserforward", "browserhome",
    "browserrefresh", "browsersearch", "browserstop", "capslock", "clear",
    "convert", "ctrl", "ctrlleft", "ctrlright", "decimal", "del", "delete",
    "divide", "down", "end", "enter", "esc", "escape", "execute",
    "f1", "f10", "f11", "f12", "f13", "f14", "f15", "f16", "f17", "f18", "f19",
    "f2", "f20", "f21", "f22", "f23", "f24", "f3", "f4", "f5", "f6", "f7",
    "f8", "f9",
    "final", "fn", "hanguel", "hangul", "hanja", "help", "home", "insert",
    "junja", "kana", "kanji", "launchapp1", "launchapp2", "launchmail",
    "launchmediaselect", "left", "modechange", "multiply", "nexttrack",
    "nonconvert",
    "num0", "num1", "num2", "num3", "num4", "num5", "num6", "num7", "num8",
    "num9", "numlock",
    "pagedown", "pageup", "pause", "pgdn", "pgup", "playpause", "prevtrack",
    "print", "printscreen", "prntscrn", "prtsc", "prtscr", "return", "right",
    "scrolllock", "select", "separator", "shift", "shiftleft", "shiftright",
    "sleep", "space", "stop", "subtract", "tab", "up",
    "volumedown", "volumemute", "volumeup",
    "win", "winleft", "winright", "yen",
    "command", "option", "optionleft", "optionright",
]

keyboard_mapping: dict[str, int | None] = {key: None for key in KEY_NAMES}
keyboard_mapping.update({
    "backspace": 0x08,   # VK_BACK
    "\b": 0x08,          # VK_BACK
    "super": 0x5B,       # VK_LWIN
    "tab": 0x09,         # VK_TAB
    "\t": 0x09,          # VK_TAB
    "clear": 0x0C,       # VK_CLEAR
    "enter": 0x0D,       # VK_RETURN
    "\n": 0x0D,          # VK_RETURN
    "return": 0x0D,      # VK_RETURN
    "shift": 0x10,       # VK_SHIFT
    "ctrl": 0x11,        # VK_CONTROL
    "alt": 0x12,         # VK_MENU
    "pause": 0x13,       # VK_PAUSE
    "capslock": 0x14,    # VK_CAPITAL
    "esc": 0x1B,         # VK_ESCAPE
    "escape": 0x1B,      # VK_ESCAPE
    "accept": 0x1E,      # VK_ACCEPT
    " ": 0x20,           # VK_SPACE
    "space": 0x20,       # VK_SPACE
    "end": 0x23,         # VK_END
    "left": 0x25,        # VK_LEFT
    "up": 0x26,          # VK_UP
    "right": 0x27,       # VK_RIGHT
    "down": 0x28,        # VK_DOWN
    "select": 0x29,      # VK_SELECT
    "insert": 0x2D,      # VK_INSERT
    "del": 0x2E,         # VK_DELETE
    "delete": 0x2E,      # VK_DELETE
    "win": 0x5B,         # VK_LWIN
    "winleft": 0x5B,     # VK_LWIN
    "winright": 0x5C,    # VK_RWIN
    "num0": 0x60,        # VK_NUMPAD0
    "num1": 0x61,        # VK_NUMPAD1
    "num2": 0x62,        # VK_NUMPAD2
    "num3": 0x63,        # VK_NUMPAD3
    "num4": 0x64,        # VK_NUMPAD4
    "num5": 0x65,        # VK_NUMPAD5
    "num6": 0x66,        # VK_NUMPAD6
    "num7": 0x67,        # VK_NUMPAD7
    "num8": 0x68,        # VK_NUMPAD8
    "num9": 0x69,        # VK_NUMPAD9
    "multiply": 0x6A,    # VK_MULTIPLY  ??? Is this the numpad *?
    "add": 0x6B,         # VK_ADD  ??? Is this the numpad +?
    "separator": 0x6C,   # VK_SEPARATOR  ??? Is this the numpad enter?
    "subtract": 0x6D,    # VK_SUBTRACT  ??? Is this the numpad -?
    "decimal": 0x6E,     # VK_DECIMAL
    "divide": 0x6F,      # VK_DIVIDE
    "numlock": 0x90,     # VK_NUMLOCK
    "shiftleft": 0xA0,   # VK_LSHIFT
    "shiftright": 0xA1,  # VK_RSHIFT
    "ctrlleft": 0xA2,    # VK_LCONTROL
    "ctrlright": 0xA3,   # VK_RCONTROL
    "altleft": 0xA4,     # VK_LMENU
    "altright": 0xA5,    # VK_RMENU
})
# fmt: on


def _load_keyboard_mapping() -> None:
    """Load Windows virtual-key mappings."""
    if os.name != "nt" or ctypes is None:
        return
    try:
        for char in map(chr, range(32, 128)):
            keyboard_mapping[char] = (
                ctypes.windll.user32.VkKeyScanA(ctypes.wintypes.WCHAR(char)),
            )
    except Exception:  # noqa: BLE001, S110
        pass


_load_keyboard_mapping()


def is_shift_character(character: str) -> bool:
    """Returns True if the character is a keyboard key that would
    require the shift key to be held down, such as uppercase letters or
    the symbols on the keyboard's number row.

    Args:
        character (str): Keyboard key.

    Returns:
        bool: ``True`` if the character requires shift.
    """
    return character.isupper() or character in SHIFT_CHARACTERS


def _key_event_data(
    key: str,
) -> tuple[int, list[tuple[int, int]]] | None:
    """Return the virtual key code and required modifiers for a key.

    Args:
        key (str): The name or character of the key.

    Returns:
        tuple[int, list[tuple[int, int]]] | None: Virtual key code and
        list of modifiers, or ``None``.
    """
    mapping_val = keyboard_mapping.get(key)
    if mapping_val is None:
        return None
    needs_shift = is_shift_character(key)
    mods, vk_code = divmod(mapping_val, 0x100)
    modifiers = [
        (mods & 4, 0x12),  # ALT
        (mods & 2, 0x11),  # CTRL
        (mods & 1 or needs_shift, 0x10),  # SHIFT
    ]
    return vk_code, modifiers


def key_down(key: str) -> None:
    """Performs a keyboard key press down without release. This will put
    that key in a held down state.

    Args:
        key (str): The key to be pressed down. Valid names are listed in
            ``KEY_NAMES``.

    Returns:
        None
    """
    if os.name != "nt" or ctypes is None:
        return
    event_data = _key_event_data(key)
    if event_data is None:
        return
    vk_code, modifiers = event_data
    for apply_mod, vk_mod in modifiers:
        if apply_mod:
            ctypes.windll.user32.keybd_event(vk_mod, 0, KEYEVENTF_KEYDOWN, 0)
    ctypes.windll.user32.keybd_event(vk_code, 0, KEYEVENTF_KEYDOWN, 0)
    for apply_mod, vk_mod in reversed(modifiers):
        if apply_mod:
            ctypes.windll.user32.keybd_event(vk_mod, 0, KEYEVENTF_KEYUP, 0)


def key_up(key: str) -> None:
    """Performs a keyboard key release (without the press down
    beforehand).

    Args:
        key (str): The key to be released up. Valid names are listed in
            ``KEY_NAMES``.

    Returns:
        None
    """
    if os.name != "nt" or ctypes is None:
        return
    event_data = _key_event_data(key)
    if event_data is None:
        return
    vk_code, modifiers = event_data
    for apply_mod, vk_mod in modifiers:
        if apply_mod:
            ctypes.windll.user32.keybd_event(vk_mod, 0, 0, 0)
    ctypes.windll.user32.keybd_event(vk_code, 0, KEYEVENTF_KEYUP, 0)
    for apply_mod, vk_mod in reversed(modifiers):
        if apply_mod:
            ctypes.windll.user32.keybd_event(vk_mod, 0, KEYEVENTF_KEYUP, 0)
