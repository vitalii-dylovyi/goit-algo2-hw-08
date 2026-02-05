"""
Завдання 2. Rate Limiter з алгоритмом Sliding Window.
Обмеження частоти повідомлень у чаті: вікно 10 с, макс. 1 повідомлення у вікні.
"""

import random
import time
from collections import deque
from typing import Dict


class SlidingWindowRateLimiter:
    """Обмежувач частоти повідомлень: Sliding Window (вікно в секундах, макс. запитів у вікні)."""

    def __init__(self, window_size: int = 10, max_requests: int = 1):
        self.window_size = window_size
        self.max_requests = max_requests
        # user_id -> deque з timestamps повідомлень у поточному вікні
        self._windows: Dict[str, deque] = {}

    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        """Видаляє застарілі запити з вікна; якщо вікно порожні — видаляє запис користувача."""
        if user_id not in self._windows:
            return
        q = self._windows[user_id]
        cutoff = current_time - self.window_size
        while q and q[0] < cutoff:
            q.popleft()
        if not q:
            del self._windows[user_id]

    def can_send_message(self, user_id: str) -> bool:
        """Перевіряє, чи можна відправити повідомлення в поточному часовому вікні."""
        current_time = time.monotonic()
        self._cleanup_window(user_id, current_time)
        if user_id not in self._windows:
            return True
        return len(self._windows[user_id]) < self.max_requests

    def record_message(self, user_id: str) -> bool:
        """Записує повідомлення, якщо дозволено; повертає True якщо прийнято, інакше False."""
        if not self.can_send_message(user_id):
            return False
        current_time = time.monotonic()
        if user_id not in self._windows:
            self._windows[user_id] = deque()
        self._windows[user_id].append(current_time)
        return True

    def time_until_next_allowed(self, user_id: str) -> float:
        """Повертає час очікування (секунди) до можливості відправити наступне повідомлення."""
        current_time = time.monotonic()
        self._cleanup_window(user_id, current_time)
        if user_id not in self._windows or len(self._windows[user_id]) < self.max_requests:
            return 0.0
        oldest = self._windows[user_id][0]
        wait = (oldest + self.window_size) - current_time
        return max(0.0, wait)


def test_rate_limiter():
    """Демонстрація роботи Sliding Window Rate Limiter."""
    random.seed(42)  # для відтворюваності виводу, близького до прикладу
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    print("\n=== Симуляція потоку повідомлень ===")
    for message_id in range(1, 11):
        user_id = message_id % 5 + 1
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))
        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")
        time.sleep(random.uniform(0.1, 1.0))

    print("\nОчікуємо 4 секунди...")
    time.sleep(4)

    print("\n=== Нова серія повідомлень після очікування ===")
    for message_id in range(11, 21):
        user_id = message_id % 5 + 1
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))
        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")
        time.sleep(random.uniform(0.1, 1.0))


if __name__ == "__main__":
    test_rate_limiter()
