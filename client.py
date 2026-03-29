"""
Практическая работа 1 — Клиентская часть
client.py: отправляет N запросов одновременно через потоки

Использование:
    python client.py              # 5 запросов (по умолчанию)
    python client.py 10           # 10 запросов
    python client.py 10 9090      # 10 запросов на порт 9090
"""

import sys
import threading
import time
import urllib.request
import urllib.error

# ---------- параметры ----------
URL = "http://127.0.0.1:8080/"
N_CLIENTS = int(sys.argv[1]) if len(sys.argv) > 1 else 5
if len(sys.argv) > 2:
    URL = f"http://127.0.0.1:{sys.argv[2]}/"
# --------------------------------


results: list[tuple[int, float, str]] = []  # (номер, время, ответ/ошибка)
lock = threading.Lock()


def send_request(client_id: int) -> None:
    """Выполняет один HTTP-запрос и записывает результат."""
    t0 = time.time()
    try:
        with urllib.request.urlopen(URL, timeout=60) as resp:
            body = resp.read().decode()
        elapsed = time.time() - t0
        with lock:
            results.append((client_id, elapsed, body.strip()))
        print(f"  [клиент {client_id:02d}] ✓  {elapsed:.2f} с")
    except urllib.error.URLError as exc:
        elapsed = time.time() - t0
        msg = f"ОШИБКА: {exc}"
        with lock:
            results.append((client_id, elapsed, msg))
        print(f"  [клиент {client_id:02d}] ✗  {elapsed:.2f} с  {msg}")


def main() -> None:
    print(f"Запуск {N_CLIENTS} клиентов → {URL}")
    print("-" * 50)

    threads = [
        threading.Thread(target=send_request, args=(i + 1,), name=f"Client-{i + 1}")
        for i in range(N_CLIENTS)
    ]

    wall_start = time.time()

    # Запустить все потоки разом
    for t in threads:
        t.start()

    # Подождать всех
    for t in threads:
        t.join()

    wall = time.time() - wall_start
    print("-" * 50)
    print(f"Все {N_CLIENTS} запросов завершены за {wall:.2f} с (общее реальное время)\n")

    # Итоговый отчёт
    results.sort(key=lambda x: x[0])
    print("=== ИТОГ ===")
    for cid, elapsed, body in results:
        first_line = body.splitlines()[0] if body else "(пусто)"
        status = "✓" if not body.startswith("ОШИБКА") else "✗"
        print(f"  {status} клиент {cid:02d}  {elapsed:.2f} с  |  {first_line}")


if __name__ == "__main__":
    main()
