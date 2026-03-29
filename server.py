"""
Практическая работа 1 — Многопоточный HTTP-эхо-сервер
server.py: каждому клиенту — отдельный поток (threading.Thread)
"""

import socket
import threading
import time

HOST = "0.0.0.0"
PORT = 8080
DELAY = 10          # имитация тяжёлой задачи (сек)
MULTITHREADED = True  # False → однопоточный режим (для контрольного вопроса)


def handle_client(client_socket: socket.socket, addr: tuple) -> None:
    """Обработчик одного клиентского соединения."""
    thread_name = threading.current_thread().name
    print(f"[{thread_name}] Принято соединение от {addr}")

    start = time.time()
    time.sleep(DELAY)           # имитируем долгую работу (запрос к БД и т.п.)
    elapsed = time.time() - start

    body = (
        f"Привет от HTTP-эхо-сервера!\r\n"
        f"Поток:        {thread_name}\r\n"
        f"Клиент:       {addr[0]}:{addr[1]}\r\n"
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
        # Прочитаем входящий запрос (чтобы браузер не ругался), но не анализируем
        client_socket.recv(4096)
        client_socket.sendall(response.encode())
    finally:
        client_socket.close()

    print(f"[{thread_name}] Завершён за {elapsed:.2f} с  →  {addr}")


def run_server() -> None:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(64)

    mode = "многопоточный" if MULTITHREADED else "ОДНОПОТОЧНЫЙ"
    print(f"[server] Запущен в режиме: {mode}  |  {HOST}:{PORT}  |  задержка={DELAY}с")
    print("[server] Ctrl+C для остановки\n")

    try:
        while True:
            client_sock, addr = server.accept()

            if MULTITHREADED:
                t = threading.Thread(
                    target=handle_client,
                    args=(client_sock, addr),
                    daemon=True,
                )
                t.start()
                print(f"[server] Запущен поток {t.name}  (активных: {threading.active_count() - 1})")
            else:
                # Однопоточный режим: второй клиент ждёт завершения первого
                handle_client(client_sock, addr)

    except KeyboardInterrupt:
        print("\n[server] Остановка.")
    finally:
        server.close()


if __name__ == "__main__":
    run_server()
