import argparse
import re
from pathlib import Path
from typing import Final

REPO_BLOB_URL: Final[str] = "https://github.com/proto-tools/prototools/blob/main"
DEFAULT_INPUT: Final[Path] = Path("README.md")
DEFAULT_OUTPUT: Final[Path] = Path("build/README.md")
CALLOUT_MAP: Final[dict[str, str]] = {
    "NOTE": "Note",
    "TIP": "Tip",
    "IMPORTANT": "Important",
}
CALLOUT_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^(>[ \t]*)\[!(NOTE|TIP|IMPORTANT)\][ \t]*$",
    re.MULTILINE,
)

MARKDOWN_LINK_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"(\]\()(?:\./)?(CONTRIBUTING\.md|CODE_OF_CONDUCT\.md)(?=\))",
)

HTML_LINK_PATTERN: Final[re.Pattern[str]] = re.compile(
    r'(href=["\'])(?:\./)?(CONTRIBUTING\.md|CODE_OF_CONDUCT\.md)(?=["\'])',
)


def transform_callouts(content: str) -> str:
    """Convert GitHub-style callouts into PyPI-compatible Markdown."""
    return CALLOUT_PATTERN.sub(
        lambda match: f"{match.group(1)}**{CALLOUT_MAP[match.group(2)]}**:",
        content,
    )


def transform_links(content: str) -> str:
    """Convert relative repository links into absolute GitHub URLs."""
    content = MARKDOWN_LINK_PATTERN.sub(rf"\1{REPO_BLOB_URL}/\2", content)
    return HTML_LINK_PATTERN.sub(rf"\1{REPO_BLOB_URL}/\2", content)


def transform_readme(content: str) -> str:
    """Transform README content for PyPI rendering."""
    return transform_links(transform_callouts(content))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    content = args.input.read_text(encoding="utf-8")
    transformed = transform_readme(content)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(transformed, encoding="utf-8")


if __name__ == "__main__":
    main()
