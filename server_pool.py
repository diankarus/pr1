"""
Практическая работа 1 (усложнённый вариант) — Сервер с пулом потоков
server_pool.py: фиксированный пул через ThreadPoolExecutor
"""

import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HOST = "0.0.0.0"
PORT = 8080
DELAY = 10          # имитация тяжёлой задачи (сек)
MAX_WORKERS = 3     # размер пула (попробуйте 2, 3, 5)


def handle_client(client_socket: socket.socket, addr: tuple) -> None:
    """Обработчик одного клиентского соединения (выполняется потоком из пула)."""
    thread_name = threading.current_thread().name
    print(f"[{thread_name}] ← {addr}  начинает обработку")

    start = time.time()
    time.sleep(DELAY)
    elapsed = time.time() - start

    body = (
        f"Привет от HTTP-сервера с пулом потоков!\r\n"
        f"Поток:        {thread_name}\r\n"
        f"Клиент:       {addr[0]}:{addr[1]}\r\n"
        f"Размер пула:  MAX_WORKERS={MAX_WORKERS}\r\n"
        f"Время сна:    {elapsed:.2f} с\r\n"
        f"Метка:        {time.strftime('%H:%M:%S')}\r\n"
    )
    response = (
        "HTTP/1.1 200 OK\r\n"
        "Content-Type: text/plain; charset=utf-8\r\n"
        f"Content-Length: {len(body.encode())}\r\n"
        "Connection: close\r\n"
        "\r\n"
        + body
    )

    try:
        client_socket.recv(4096)
        client_socket.sendall(response.encode())
    finally:
        client_socket.close()

    print(f"[{thread_name}] ✓ {addr}  завершён за {elapsed:.2f} с")


def run_server() -> None:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(128)

    print(f"[pool-server] Запущен  |  {HOST}:{PORT}  |  MAX_WORKERS={MAX_WORKERS}  |  задержка={DELAY}с")
    print("[pool-server] Ctrl+C для остановки\n")

    # Ответы на контрольные вопросы (в комментариях):
    #
    # 1. Что если MAX_WORKERS=2, а пришло 10 запросов?
    #    → 2 запроса немедленно обрабатываются; остальные 8 ждут в очереди executor.
    #    Когда один из рабочих потоков освобождается, он берёт следующую задачу.
    #
    # 2. Жизненный цикл потоков в пуле:
    #    → После выполнения задачи поток НЕ завершается. Он возвращается в пул и ждёт
    #    новой задачи. Это устраняет overhead на создание/уничтожение потоков.
    #
    # 3. Graceful Shutdown:
    #    → executor.shutdown(wait=True) — ждёт завершения всех активных задач,
    #    не принимает новых. Вызывается в блоке finally ниже.

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        try:
            conn_count = 0
            while True:
                client_sock, addr = server.accept()
                conn_count += 1
                print(f"[pool-server] Соединение #{conn_count} от {addr}  → отправлено в пул")
                executor.submit(handle_client, client_sock, addr)

        except KeyboardInterrupt:
            print("\n[pool-server] KeyboardInterrupt — ожидаем завершения активных задач...")

    # После выхода из блока with executor.shutdown(wait=True) уже вызван автоматически
    print("[pool-server] Все задачи завершены. Сервер остановлен.")
    server.close()


if __name__ == "__main__":
    run_server()
