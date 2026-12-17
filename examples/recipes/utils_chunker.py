from prototools.utils import chunker

items = list(range(1, 10))
print("Processing items in chunks:")
for chunk in chunker(items, 3):
    print(f"-> Batch: {chunk}")
