from typing import NamedTuple, TypedDict

from prototools.models import RangeDict
from prototools.utils import text_align

PUNCTUALITY_POINTS = RangeDict(
    {0: 10, (1, 2): 8, (3, 5): 6, (6, 8): 4, (9, float("inf")): 0}
)
BONUS_RATES = RangeDict(
    {(0, 10): 2.5, (11, 13): 5.0, (14, 16): 7.5, (17, 19): 10.0, 20: 12.5}
)
PERFORMANCE_POINTS = {0: 10, 1: 8, 2: 5, 3: 1}


class EmployeeRecord(TypedDict):
    tardiness: int
    remarks: int


class EvaluationResult(NamedTuple):
    punctuality: int
    performance: int
    total_score: int
    bonus_rate: float


def evaluate_employee(employee: EmployeeRecord) -> EvaluationResult:
    punctuality = PUNCTUALITY_POINTS[employee["tardiness"]]
    performance = PERFORMANCE_POINTS.get(employee["remarks"], 0)
    total_score = punctuality + performance
    bonus_rate = BONUS_RATES[total_score]
    return EvaluationResult(punctuality, performance, total_score, bonus_rate)

def display(result: EvaluationResult) -> None:
    items = {
        "Punctuality": result.punctuality,
        "Performance": result.performance,
        "Total Score": result.total_score,
        "Bonus": f"{result.bonus_rate}%",
    }
    print(text_align("Results", align="center", style="double"))
    for label, value in items.items():
        print(text_align(f"{label}: {value}", style="dot"))

def main() -> None:
    employee: EmployeeRecord = {"tardiness": 2, "remarks": 3}
    result = evaluate_employee(employee)
    display(result)


if __name__ == "__main__":
    main()
