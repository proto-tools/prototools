from datetime import date

from prototools.colors import cyan, gruvbox, red, yellow
from prototools.components import Footer, Header, Style, Text

components = [
    Header(
        style=Style(color=gruvbox.magenta),
        title=cyan("ProtoTools"),
        subtitle="https://pypi.org/projects/prototools",
        show_bottom=True,
    ),
    Text(
        style=Style(color=gruvbox.red),
        text=yellow(
            "ProtoTools is a toolkit for building interactive command-line"
            " applications and terminal user interfaces."
        ),
        text_align="right",
        show_bottom=True,
    ),
    Footer(
        style=Style(color=gruvbox.yellow),
        text=red(f"Copyright © 2021 - {date.today().year}"),
        text_align="right",
    ),
]
for component in components:
    print(component.to_str())
