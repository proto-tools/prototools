from typing import Any

import pytest

from prototools.core.progressbar import ProgressBar, progressbar


def _wrap_tag(tag: str) -> Any:
    """Return a lightweight colorizer function that wraps text in ``tag``."""

    def _colorize(text: str) -> str:
        return f"<{tag}>{text}</{tag}>"

    return _colorize


def test_progressbar_init_rejects_invalid_total_and_width():
    with pytest.raises(ValueError, match="total must be >= 0"):
        ProgressBar(-1)
    with pytest.raises(ValueError, match="width must be > 0"):
        ProgressBar(10, width=0)
    with pytest.raises(ValueError, match="width must be > 0"):
        ProgressBar(10, width=-5)


def test_progressbar_render_clamps_count_and_handles_zero_total():
    bar = ProgressBar(0, width=10, prefix="Init: ", spinner=True)
    rendered_zero = bar.render(0)
    assert rendered_zero.startswith("Init: " + ("█" * 10) + "| 00/00 [100]%    ")
    bounded = ProgressBar(5, width=10, spinner=False)
    assert bounded.render(-3) == ("░" * 10) + "| 00/05 [00]%"
    assert bounded.render(99) == ("█" * 10) + "| 05/05 [100]%"


def test_progressbar_render_status_flags():
    pct_only = ProgressBar(10, width=4, spinner=False, percentage=True, units=False)
    assert pct_only.render(5) == "██░░| [50]%"
    units_only = ProgressBar(10, width=4, spinner=False, percentage=False, units=True)
    assert units_only.render(5) == "██░░| 05/10"
    plain = ProgressBar(10, width=4, spinner=False, percentage=False, units=False)
    assert plain.render(5) == "██░░|"


def test_progressbar_applies_fg_bg_and_spinner_colors():
    bar = ProgressBar(
        4,
        width=4,
        prefix="Sync ",
        spinner=True,
        fg=_wrap_tag("fg"),
        bg=_wrap_tag("bg"),
        spinner_color=_wrap_tag("sp"),
    )

    active = bar.render(2)
    assert (
        "<fg>█</fg><fg>█</fg><bg>░</bg><bg>░</bg>| 02/04 [50]% <sp>▁▃▅</sp>" in active
    )
    completed = bar.render(4)
    assert "<fg>█</fg><fg>█</fg><fg>█</fg><fg>█</fg>| 04/04 [100]%    " in completed


def test_progressbar_update_and_finish_write_to_stdout(
    capsys: pytest.CaptureFixture[str],
):
    bar = ProgressBar(2, width=4, spinner=False)
    bar.update(1)
    bar.finish()
    captured = capsys.readouterr()
    assert captured.out == "██░░| 01/02 [50]%\r\n"


def test_progressbar_iterates_all_items_and_updates_stdout(
    capsys: pytest.CaptureFixture[str],
):
    source = ["a", "b", "c"]
    collected = list(progressbar(source, width=3, prefix="Job: ", spinner=False))
    captured = capsys.readouterr()
    assert collected == ["a", "b", "c"]
    assert "Job: ░░░| 00/03 [00]%\r" in captured.out
    assert "Job: ███| 03/03 [100]%\r\n" in captured.out
