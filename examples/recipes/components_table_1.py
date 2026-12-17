from prototools.components import Table

guitarist = [
    ["First Name", "Last Name"],
    ["Jimi", "Hendrix"],
    ["Joe", "Satriani"],
    ["Steve", "Vai"],
    ["Yngwie", "Malmsteen"],
    ["Paul", "Gilbert"],
    ["Ritchie", "Blackmore"],
    ["John", "Petrucci"],
    ["Eric", "Clapton"],
]

users = [
    ["", "sex", "age"],
    ["Alice", "F", 24],
    ["Bob", "M", 19],
    ["Jane", "F", 28],
    ["John", "M", 37],
]

data = [
    ["Name", "Country", "Age"],
    ["Alice", "USA", 24],
    ["Bob", "Canada", 19],
    ["Jane", "UK", 28],
    ["John", "USA", 37],
]

stats = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Sydney", 2058, 4336374, 1214.8],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
]
stats_headers = ["City name", "Area", "Population", "Annual Rainfall"]

print(Table(guitarist).to_str())
print(Table(users, border="ascii").to_str())
print(Table(data, border="double").to_str())
print(Table(stats, border="heavy", headers=stats_headers).to_str())
