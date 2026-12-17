from prototools.components import Table
from prototools.matrix import arange, flip_vertical, transpose
from prototools.utils import normalize_table_data

xs = arange(3, 3)

print(Table(xs, border="borderless", headless=True).to_str())
print(Table(flip_vertical(xs), headless=True, inner=True, border="heavy").to_str())
print(Table(transpose(xs), headless=True, border="dot").to_str())

print(Table({"name": "John", "age": 30}).to_str())

data = [
    {"name": "John", "age": 30, "title": "Mr."},
    {"name": "Jane", "age": 28, "title": "Ms."},
]
headers, data = normalize_table_data(data)
print(Table(data, headers=headers).to_str())

table = Table(data=[["Alice", 30], ["Bob", 25]], headers=["Name", "Age"])
print(table.to_str())
print(f"Columns widths: {table.column_widths}")
