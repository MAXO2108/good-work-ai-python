import unittest
from solution import build_schedule


class TestBasicScenarios(unittest.TestCase):
    """Базовые сценарии из условия и простые случаи."""

    def test_example_from_task(self):
        tasks = [
            {"id": "A", "duration": 3, "deadline": 3, "deps": []},
            {"id": "B", "duration": 2, "deadline": 6, "deps": ["A"]},
            {"id": "C", "duration": 1, "deadline": 5, "deps": []},
        ]
        self.assertEqual(build_schedule(tasks), ["A", "C", "B"])

    def test_single_task(self):
        tasks = [{"id": "A", "duration": 2, "deadline": 5, "deps": []}]
        self.assertEqual(build_schedule(tasks), ["A"])

    def test_single_task_exact_deadline(self):
        """finish == deadline допустимо."""
        tasks = [{"id": "A", "duration": 5, "deadline": 5, "deps": []}]
        self.assertEqual(build_schedule(tasks), ["A"])

    def test_linear_chain(self):
        tasks = [
            {"id": "A", "duration": 1, "deadline": 10, "deps": []},
            {"id": "B", "duration": 1, "deadline": 10, "deps": ["A"]},
            {"id": "C", "duration": 1, "deadline": 10, "deps": ["B"]},
        ]
        self.assertEqual(build_schedule(tasks), ["A", "B", "C"])

    def test_independent_tasks_edd_order(self):
        tasks = [
            {"id": "X", "duration": 1, "deadline": 10, "deps": []},
            {"id": "Y", "duration": 1, "deadline": 5, "deps": []},
            {"id": "Z", "duration": 1, "deadline": 7, "deps": []},
        ]
        self.assertEqual(build_schedule(tasks), ["Y", "Z", "X"])

    def test_diamond_dependencies(self):
        tasks = [
            {"id": "A", "duration": 1, "deadline": 10, "deps": []},
            {"id": "B", "duration": 1, "deadline": 10, "deps": ["A"]},
            {"id": "C", "duration": 1, "deadline": 10, "deps": ["A"]},
            {"id": "D", "duration": 1, "deadline": 10, "deps": ["B", "C"]},
        ]
        result = build_schedule(tasks)
        self.assertEqual(len(result), 4)
        self.assertEqual(result[0], "A")
        self.assertEqual(result[-1], "D")
        self.assertEqual(set(result[1:3]), {"B", "C"})


class TestDeadlines(unittest.TestCase):
    """Соблюдение дедлайнов и невозможные расписания."""

    def test_impossible_single_task(self):
        tasks = [{"id": "A", "duration": 5, "deadline": 3, "deps": []}]
        self.assertEqual(build_schedule(tasks), [])

    def test_impossible_chain(self):
        tasks = [
            {"id": "A", "duration": 4, "deadline": 10, "deps": []},
            {"id": "B", "duration": 4, "deadline": 5, "deps": ["A"]},
        ]
        self.assertEqual(build_schedule(tasks), [])

    def test_possible_with_tight_deadlines(self):
        tasks = [
            {"id": "A", "duration": 1, "deadline": 1, "deps": []},
            {"id": "B", "duration": 1, "deadline": 2, "deps": ["A"]},
            {"id": "C", "duration": 1, "deadline": 3, "deps": ["B"]},
        ]
        self.assertEqual(build_schedule(tasks), ["A", "B", "C"])

    def test_edd_order_critical(self):
        """Не-EDD порядок нарушил бы дедлайн Short."""
        tasks = [
            {"id": "Long", "duration": 3, "deadline": 10, "deps": []},
            {"id": "Short", "duration": 1, "deadline": 1, "deps": []},
        ]
        self.assertEqual(build_schedule(tasks), ["Short", "Long"])


class TestEmptyAndBoundary(unittest.TestCase):
    """Пустые данные и граничные значения."""

    def test_empty_list(self):
        self.assertEqual(build_schedule([]), [])

    def test_empty_list_returns_new_object(self):
        r1 = build_schedule([])
        r2 = build_schedule([])
        self.assertIsNot(r1, r2)

    def test_zero_duration(self):
        tasks = [{"id": "A", "duration": 0, "deadline": 0, "deps": []}]
        self.assertEqual(build_schedule(tasks), ["A"])

    def test_zero_deadline_nonzero_duration_impossible(self):
        tasks = [{"id": "A", "duration": 1, "deadline": 0, "deps": []}]
        self.assertEqual(build_schedule(tasks), [])

    def test_large_values(self):
        tasks = [{"id": "A", "duration": 10**6, "deadline": 10**9, "deps": []}]
        self.assertEqual(build_schedule(tasks), ["A"])


class TestCycles(unittest.TestCase):
    """Циклы в графе зависимостей."""

    def test_simple_cycle(self):
        tasks = [
            {"id": "A", "duration": 1, "deadline": 10, "deps": ["B"]},
            {"id": "B", "duration": 1, "deadline": 10, "deps": ["A"]},
        ]
        self.assertEqual(build_schedule(tasks), [])

    def test_self_loop(self):
        tasks = [{"id": "A", "duration": 1, "deadline": 10, "deps": ["A"]}]
        self.assertEqual(build_schedule(tasks), [])

    def test_cycle_with_independent_task(self):
        tasks = [
            {"id": "A", "duration": 1, "deadline": 10, "deps": ["B"]},
            {"id": "B", "duration": 1, "deadline": 10, "deps": ["A"]},
            {"id": "C", "duration": 1, "deadline": 10, "deps": []},
        ]
        self.assertEqual(build_schedule(tasks), [])

    def test_three_node_cycle(self):
        tasks = [
            {"id": "A", "duration": 1, "deadline": 10, "deps": ["C"]},
            {"id": "B", "duration": 1, "deadline": 10, "deps": ["A"]},
            {"id": "C", "duration": 1, "deadline": 10, "deps": ["B"]},
        ]
        self.assertEqual(build_schedule(tasks), [])


class TestInvalidInput(unittest.TestCase):
    """Некорректный ввод — все случаи должны бросать ValueError."""

    def test_unknown_dependency(self):
        tasks = [{"id": "A", "duration": 1, "deadline": 10, "deps": ["Z"]}]
        with self.assertRaises(ValueError) as ctx:
            build_schedule(tasks)
        self.assertIn("Z", str(ctx.exception))
        self.assertIn("A", str(ctx.exception))

    def test_unknown_dependency_among_valid(self):
        tasks = [
            {"id": "A", "duration": 1, "deadline": 10, "deps": []},
            {"id": "B", "duration": 1, "deadline": 10, "deps": ["A", "MISSING"]},
        ]
        with self.assertRaises(ValueError):
            build_schedule(tasks)

    def test_duplicate_ids(self):
        tasks = [
            {"id": "A", "duration": 1, "deadline": 10, "deps": []},
            {"id": "A", "duration": 2, "deadline": 10, "deps": []},
        ]
        with self.assertRaises(ValueError) as ctx:
            build_schedule(tasks)
        self.assertIn("A", str(ctx.exception))

    def test_negative_duration(self):
        tasks = [{"id": "A", "duration": -5, "deadline": 10, "deps": []}]
        with self.assertRaises(ValueError):
            build_schedule(tasks)

    def test_negative_deadline(self):
        tasks = [{"id": "A", "duration": 1, "deadline": -1, "deps": []}]
        with self.assertRaises(ValueError):
            build_schedule(tasks)

    def test_non_int_duration_float(self):
        tasks = [{"id": "A", "duration": 1.5, "deadline": 10, "deps": []}]
        with self.assertRaises(ValueError):
            build_schedule(tasks)

    def test_non_int_duration_str(self):
        tasks = [{"id": "A", "duration": "3", "deadline": 10, "deps": []}]
        with self.assertRaises(ValueError):
            build_schedule(tasks)

    def test_non_int_deadline(self):
        tasks = [{"id": "A", "duration": 1, "deadline": 5.0, "deps": []}]
        with self.assertRaises(ValueError):
            build_schedule(tasks)

    def test_bool_duration_rejected(self):
        """bool — подкласс int, но не должен приниматься как duration."""
        tasks = [{"id": "A", "duration": True, "deadline": 10, "deps": []}]
        with self.assertRaises(ValueError):
            build_schedule(tasks)


class TestInvariants(unittest.TestCase):
    """Проверка инвариантов на произвольных наборах."""

    def _check(self, tasks, schedule):
        if not schedule:
            return
        by_id = {t["id"]: t for t in tasks}
        seen = set()
        current = 0
        for tid in schedule:
            task = by_id[tid]
            for dep in task["deps"]:
                self.assertIn(dep, seen, f"{tid} запущена до {dep}")
            current += task["duration"]
            self.assertLessEqual(current, task["deadline"],
                                 f"Дедлайн {tid} нарушен")
            seen.add(tid)

    def test_invariants_small_graph(self):
        tasks = [
            {"id": "A", "duration": 2, "deadline": 4, "deps": []},
            {"id": "B", "duration": 1, "deadline": 3, "deps": []},
            {"id": "C", "duration": 1, "deadline": 10, "deps": ["A", "B"]},
        ]
        schedule = build_schedule(tasks)
        self.assertNotEqual(schedule, [])
        self._check(tasks, schedule)

    def test_all_tasks_scheduled(self):
        tasks = [
            {"id": "A", "duration": 1, "deadline": 10, "deps": []},
            {"id": "B", "duration": 1, "deadline": 10, "deps": []},
            {"id": "C", "duration": 1, "deadline": 10, "deps": []},
        ]
        schedule = build_schedule(tasks)
        self.assertEqual(set(schedule), {"A", "B", "C"})
        self.assertEqual(len(schedule), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
