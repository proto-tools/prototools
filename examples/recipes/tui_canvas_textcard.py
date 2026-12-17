from prototools.tui import Canvas, TextCard

canvas = Canvas(width=20, height=6)
canvas.draw(TextCard(x=1, y=1, text="Prototools", rounded=True))
canvas.show()
