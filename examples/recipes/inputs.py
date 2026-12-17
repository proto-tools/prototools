from prototools.inputs import int_input, str_input, yes_no_input

name = str_input(prompt="Enter your name: ", blank=False)
age = int_input(prompt="Enter your age: ", min=0, max=120)

if yes_no_input(prompt="Do you want to proceed? (y/n): "):
    print(f"Welcome, {name} (Age: {age})!")
else:
    print("Operation cancelled.")
