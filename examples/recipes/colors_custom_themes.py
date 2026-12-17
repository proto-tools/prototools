from prototools.colors import color_theme, create_color

rose_pine = color_theme("./examples/recipes/theme_rose_pine.toml")
output = create_color(fg=rose_pine.bright.red)
print(output("Loaded color from TOML rose_pine (Rose Pine)!"))
