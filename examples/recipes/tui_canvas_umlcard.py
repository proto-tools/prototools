from dataclasses import dataclass
from random import choice, randint
from statistics import mean

from prototools.tui import Canvas, UmlCard
from prototools.utils import retrieve_attributes, retrieve_methods


class Person:
    def __init__(self, gender: str, age: int) -> None:
        self.gender = gender
        self.age = age

    def is_older_than(self, age: int) -> bool:
        return self.age > age


@dataclass
class Statistics:
    people: list[Person]

    def average_age(self) -> float:
        return mean(p.age for p in self.people) if self.people else 0.0

    def average_age_by_gender(self, gender: str) -> float:
        ages = [p.age for p in self.people if p.gender == gender]
        return mean(ages) if ages else 0.0

    def count_by_gender_older_than(self, gender: str, min_age: int) -> int:
        return sum(
            1 for p in self.people if p.gender == gender and p.is_older_than(min_age)
        )

    def max_age(self) -> int:
        return max((p.age for p in self.people), default=0)


def draw_uml() -> None:
    canvas = Canvas(width=40, height=12)
    canvas.draw(
        UmlCard(
            x=1,
            y=1,
            name=Person.__name__,
            attributes=retrieve_attributes(Person),
            methods=retrieve_methods(Person),
        )
    )
    canvas.draw(
        UmlCard(
            x=10,
            y=1,
            name=Statistics.__name__,
            attributes=retrieve_attributes(Statistics),
            methods=retrieve_methods(Statistics),
        )
    )
    canvas.show()


def main() -> None:
    stats = Statistics(
        [Person(choice(("male", "female")), randint(15, 80)) for _ in range(10)]
    )
    print(f"Average age: {stats.average_age():.2f}")
    print(f"Average age of men: {stats.average_age_by_gender('male'):.2f}")
    print(f"Women older than 30: {stats.count_by_gender_older_than('female', 30)}")
    print(f"Max age entered: {stats.max_age()}")


if __name__ == "__main__":
    draw_uml()
    main()
