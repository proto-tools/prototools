from __future__ import annotations

import importlib.resources
import logging
import textwrap
from argparse import ArgumentParser, Namespace, RawDescriptionHelpFormatter
from pathlib import Path

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(message)s")

_TEMPLATES: dict[str, str] = {"function": "function_based.py", "class": "class_base.py"}


def _parse_args(argv: list[str] | None = None) -> Namespace:
    parser = ArgumentParser(
        prog="ProtoTools",
        formatter_class=RawDescriptionHelpFormatter,
        description=textwrap.dedent("""\
            ProtoTools
            ==========

                A toolkit for building interactive command-line applications and
                terminal user interfaces.
            """),
        add_help=True,
    )
    parser.add_argument(
        "-t",
        "--template",
        dest="template",
        choices=tuple(_TEMPLATES),
        default=None,
        help="Starter template to create main.py (options: function, class).",
    )
    return parser.parse_args(argv)


def _create_main(template_key: str, *, force: bool = False) -> Path:
    filename = _TEMPLATES[template_key]
    target = Path.cwd() / "main.py"
    if target.exists() and not force:
        raise FileExistsError(f"{target} already exists. Use --force to overwrite.")
    template_resource = importlib.resources.files("prototools.templates").joinpath(
        filename
    )
    content = template_resource.read_text(encoding="utf-8")
    target.write_text(content, encoding="utf-8")
    return target


def main(argv: list[str] | None = None) -> None:
    args = _parse_args(argv)
    if args.template is not None:
        try:
            target = _create_main(args.template)
        except FileExistsError as exc:
            logger.error(str(exc))
            return
        logger.info("Created %s from '%s' template.", target.name, args.template)
        return
    _parse_args(["--help"])


if __name__ == "__main__":
    main()
