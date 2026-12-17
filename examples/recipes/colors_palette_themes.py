from prototools.colors import color_theme, create_color, gruvbox, solarized, tw

slate = create_color(fg=tw.slate_050, bg=tw.slate_800)
print(slate("Tailwind"))

gruvbox_theme = color_theme("gruvbox_dark_hard")
grauvbox_red = create_color(fg=gruvbox_theme.bright.red)
gruvbox_black = create_color(fg=gruvbox_theme.bright.black)

print(grauvbox_red("This is gruvbox_red!"))
print(gruvbox_black("This is a gruvbox_black!"))

print(gruvbox.normal.yellow("Yellow", opts=("bold",)))

print(create_color(fg=solarized.normal.cyan)("Cyan"))
print(solarized.normal.green("Green"))

custom_style = create_color(opts=("bold",), fg="magenta")
print(custom_style("This is a bold magenta text!"))
