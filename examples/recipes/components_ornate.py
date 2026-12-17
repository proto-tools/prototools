from prototools.colors import gruvbox
from prototools.components import OrnateBox

BODY = (
    "Semigraphics widely used in text user interfaces to draw various"
    " geometric frames and boxes."
)

box = OrnateBox(
    title=gruvbox.normal.cyan("Box-drawing characters"),
    text=gruvbox.normal.yellow(BODY),
    footer=gruvbox.normal.green("source: Wikipedia"),
    title_align="center",
    footer_align="right",
)
box.style.set_border("double")
box.style.set_color("magenta")
print(box.to_str())
