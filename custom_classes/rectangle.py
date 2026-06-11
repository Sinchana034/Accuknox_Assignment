"""
custom_classes/rectangle.py

Rectangle class that satisfies all three requirements:
  1. Initialised with length: int and width: int.
  2. Is iterable.
  3. Iteration yields {'length': <value>} first, then {'width': <value>}.
"""


class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}

if __name__ == '__main__':
    rect = Rectangle(length=10, width=5)

    print("Iterating over Rectangle(length=10, width=5):")
    for item in rect:
        print(f"  {item}")

    print("\nUnpacking into a list:")
    print(f"  {list(rect)}")
