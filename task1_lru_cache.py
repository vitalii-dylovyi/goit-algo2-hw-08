"""
Завдання 1. Оптимізація доступу до даних за допомогою LRU-кешу.
Демонстрація прискорення багаторазових «гарячих» запитів до великого масиву.
"""

import random
import time
from collections import OrderedDict


class LRUCache:
    """LRU-кеш ємністю K. get(key) повертає -1 при cache-miss."""

    def __init__(self, capacity: int):
        self.capacity = capacity
        self._data: OrderedDict = OrderedDict()

    def get(self, key):
        if key not in self._data:
            return -1
        self._data.move_to_end(key)  # оновлюємо порядок доступу
        return self._data[key]

    def put(self, key, value):
        if key in self._data:
            self._data.move_to_end(key)
        self._data[key] = value
        while len(self._data) > self.capacity:
            self._data.popitem(last=False)

    def delete(self, key):
        """Видаляє запис за ключем (для інвалідації)."""
        if key in self._data:
            del self._data[key]

    def keys(self):
        """Повертає список ключів для лінійного проходу при інвалідації."""
        return list(self._data.keys())


# Ємність кешу для Range-запитів (за умовою K = 1000)
CACHE_CAPACITY = 1000

# Глобальний кеш для range_sum_with_cache та update_with_cache
_cache: LRUCache = LRUCache(CACHE_CAPACITY)


def range_sum_no_cache(array, left: int, right: int) -> int:
    """Повертає суму array[left : right + 1] без кешування."""
    return sum(array[left : right + 1])


def update_no_cache(array, index: int, value: int) -> None:
    """Оновлює array[index] без кешування."""
    array[index] = value


def range_sum_with_cache(array, left: int, right: int) -> int:
    """
    Повертає суму array[left : right + 1], використовуючи LRUCache.
    При cache-miss обчислює суму, зберігає в кеш і повертає результат.
    """
    key = (left, right)
    result = _cache.get(key)
    if result != -1:
        return result
    result = sum(array[left : right + 1])
    _cache.put(key, result)
    return result


def update_with_cache(array, index: int, value: int) -> None:
    """
    Оновлює array[index] і інвалідує всі діапазони в кеші,
    що містять змінений index (лінійний прохід по ключах).
    """
    array[index] = value
    for key in _cache.keys():
        L, R = key
        if L <= index <= R:
            _cache.delete(key)


def make_queries(n: int, q: int, hot_pool: int = 30, p_hot: float = 0.95, p_update: float = 0.03):
    """
    Генерує список запитів для тестування.
    n — розмір масиву, q — кількість запитів.
    hot_pool — кількість «гарячих» діапазонів, p_hot — ймовірність вибору з них,
    p_update — частка запитів Update.
    """
    hot = [
        (random.randint(0, n // 2), random.randint(n // 2, n - 1))
        for _ in range(hot_pool)
    ]
    queries = []
    for _ in range(q):
        if random.random() < p_update:
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


def run_without_cache(array, queries) -> float:
    """Виконує всі запити без кешу, повертає час у секундах."""
    arr = array.copy()
    t0 = time.perf_counter()
    for q in queries:
        if q[0] == "Range":
            range_sum_no_cache(arr, q[1], q[2])
        else:
            update_no_cache(arr, q[1], q[2])
    return time.perf_counter() - t0


def run_with_cache(array, queries) -> float:
    """Виконує всі запити з LRU-кешем, повертає час у секундах."""
    global _cache
    _cache = LRUCache(CACHE_CAPACITY)
    arr = array.copy()
    t0 = time.perf_counter()
    for q in queries:
        if q[0] == "Range":
            range_sum_with_cache(arr, q[1], q[2])
        else:
            update_with_cache(arr, q[1], q[2])
    return time.perf_counter() - t0


def main():
    n = 100_000
    q = 50_000
    random.seed(42)
    array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03)

    print("Завдання 1. LRU-кеш для Range/Update запитів")
    print("=" * 50)
    print(f"Масив: N = {n}, Запитів: Q = {q}, Ємність кешу: K = {CACHE_CAPACITY}")
    print()

    time_no_cache = run_without_cache(array, queries)
    time_with_cache = run_with_cache(array, queries)
    speedup = time_no_cache / time_with_cache if time_with_cache > 0 else 0

    print("Результати вимірювання:")
    print(f"Без кешу :  {time_no_cache:.2f} c")
    print(f"LRU-кеш  :  {time_with_cache:.2f} c  (прискорення ×{speedup:.1f})")
    print()
    print("Готово.")


if __name__ == "__main__":
    main()
