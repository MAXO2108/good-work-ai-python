from typing import Any
import heapq


def build_schedule(tasks: list[dict[str, Any]]) -> list[str]:
    """Возвращает порядок выполнения задач, при котором все дедлайны соблюдены.

    Задачи выполняются последовательно на одном исполнителе. Среди готовых
    задач (чьи зависимости уже завершены) выбирается задача с ближайшим
    дедлайном — правило EDD (Earliest Due Date), оптимальное для 1||Lmax.

    Если расписание невозможно (нарушен дедлайн или есть цикл), возвращается
    пустой список.

    Raises:
        ValueError: при дублирующихся id, неизвестных зависимостях,
                    отрицательных duration/deadline или неверных типах.
    """
    if not tasks:
        return []

    # --- Валидация входных данных ---
    by_id: dict[str, dict[str, Any]] = {}
    for t in tasks:
        tid = t["id"]
        if tid in by_id:
            raise ValueError(f"Дублирующийся id задачи: {tid!r}")
        by_id[tid] = t

    for t in tasks:
        tid = t["id"]
        if not isinstance(t["duration"], int) or isinstance(t["duration"], bool):
            raise ValueError(f"duration задачи {tid!r} должен быть int")
        if not isinstance(t["deadline"], int) or isinstance(t["deadline"], bool):
            raise ValueError(f"deadline задачи {tid!r} должен быть int")
        if t["duration"] < 0:
            raise ValueError(f"Отрицательная duration у задачи {tid!r}")
        if t["deadline"] < 0:
            raise ValueError(f"Отрицательный deadline у задачи {tid!r}")
        for dep in t["deps"]:
            if dep not in by_id:
                raise ValueError(
                    f"Неизвестная зависимость {dep!r} у задачи {tid!r}"
                )

    # --- Построение графа ---
    indegree: dict[str, int] = {t["id"]: len(t["deps"]) for t in tasks}
    dependents: dict[str, list[str]] = {t["id"]: [] for t in tasks}
    for t in tasks:
        for dep in t["deps"]:
            dependents[dep].append(t["id"])

    # --- Куча готовых задач по ближайшему дедлайну ---
    ready: list[tuple[int, str]] = [
        (by_id[tid]["deadline"], tid)
        for tid, deg in indegree.items() if deg == 0
    ]
    heapq.heapify(ready)

    schedule: list[str] = []
    current_time: int = 0
    remaining: int = len(tasks)

    while ready and remaining:
        deadline, tid = heapq.heappop(ready)
        task = by_id[tid]

        finish = current_time + task["duration"]
        if finish > deadline:
            return []

        current_time = finish
        schedule.append(tid)
        remaining -= 1

        for nxt in dependents[tid]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(ready, (by_id[nxt]["deadline"], nxt))

    return schedule if remaining == 0 else []


if __name__ == "__main__":
    tasks = [
        {"id": "A", "duration": 3, "deadline": 3, "deps": []},
        {"id": "B", "duration": 2, "deadline": 6, "deps": ["A"]},
        {"id": "C", "duration": 1, "deadline": 5, "deps": []},
    ]
    print(build_schedule(tasks))  # ['A', 'C', 'B']
