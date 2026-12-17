from prototools.colors import create_color, gruvbox, solarized, tw

success = create_color(fg=tw.stone_200, bg=tw.green_700)
print(success("Success".center(12, " ")))

error = create_color(fg=gruvbox.bright.white, bg=gruvbox.bright.red)
print(error("Error".center(12, " ")))

warning = create_color(fg=solarized.normal.white, bg=solarized.normal.yellow)
print(warning("Warning".center(12, " ")))

brand = create_color(fg="#ffd43b", bg="#4b8bbe")
print(brand("Python".center(12, " ")))
