import time

from .windows import key_down, key_up


def press(
    keys: str | list[str],
    presses: int = 1,
    interval: float = 0.0,
    _pause: bool = True,
) -> None:
    """Performs a keyboard key press down, followed by a release.

    Args:
        key (str | list[str]): The key to be pressed. Valid names are
            listed in ``KEYBOARD_KEYS``. Can also be a list of such
            strings.
        presses (integer): The number of press repetitions. Defaults to
            ``1``.
        interval (float): How many seconds between each press. Defaults
            to ``0.0``.
        _pause (bool): Pause flag. Defaults to ``True``.
    """
    if isinstance(keys, str):
        key_list = [keys.lower() if len(keys) > 1 else keys]
    else:
        key_list = [key.lower() if len(key) > 1 else key for key in keys]
    interval = float(interval)
    for _ in range(presses):
        for k in key_list:
            key_down(k)
            key_up(k)
        if interval > 0:
            time.sleep(interval)


def typewrite(
    message: str | list[str], interval: float = 0.0, _pause: bool = True
) -> None:
    """Performs a keyboard key press down, followed by a release, for
    each of the characters in message.

    The message argument can also be list of strings, in which case
    any valid keyboard name can be used.
    Since this performs a sequence of keyboard presses and does not
    hold down keys, it cannot be used to perform keyboard shortcuts.

    Args:
        message (str | list[str]): If a string, the characters to be
            pressed. If a list, the key names of the keys to press
            in order. Valid names are listed in ``KEYBOARD_KEYS``.
        interval (float): Seconds in between each press. Defaults to
            ``0.0``.
        _pause (bool): Pause flag. Defaults to ``True``.

    Returns:
        None
    """
    interval = float(interval)  # TODO - this should be taken out.
    for key in message:
        if len(key) > 1:
            key = key.lower()
        press(key, _pause=False)
        if interval > 0:
            time.sleep(interval)
