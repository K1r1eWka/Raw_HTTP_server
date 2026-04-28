# # Импортирует стандартный модуль Python для работы с сетью (TCP/UDP соединения).
# import socket

# # AF_INET — используем IPv4 (обычные IP-адреса вроде 127.0.0.1)
# # SOCK_STREAM — протокол TCP (надёжная передача данных, с подтверждением)
# server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# # Разрешает повторно использовать тот же порт сразу после перезапуска сервера. Без этого при быстром рестарте получишь ошибку Address already in use.
# server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
# # Привязывает сокет к адресу localhost (только локальная машина) и порту 8080. После этого сервер "занимает" этот порт.
# server.bind(('localhost', 8090))
# # Пока сервер обрабатывает Клиента 1 (например, читает его запрос) — остальные стоят в очереди. Число 5 — это и есть размер этой очереди.
# # Если одновременно придут 10 клиентов, а listen(5) — 5 из них получат отказ в подключении.
# server.listen(5)
# print('Server is listening on port 8080...')

# while True:
#     # Когда клиент пришёл — возвращает два объекта:
#     # conn — новый сокет для общения с этим конкретным клиентом
#     # addr — его IP и порт, например ('127.0.0.1', 54321)
#     conn, addr = server.accept()
#     # Читает данные от клиента — максимум 4096 байт. Это и есть сырой HTTP-запрос вида:
#     raw = conn.recv(4096)
#     print(f"Ответ от клиента: {raw.decode()}")  # ← вот он, сырой HTTP

#     response = b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n<h1>Hello!</h1>"
#     conn.sendall(response)
#     conn.close()

import socket
import json

# --- MODEL ---
tasks = []
next_id = 1

def create_task(title):
    global next_id
    t = {"id": next_id, "title": title}
    tasks.append(t)
    next_id += 1
    return t

# --- VIEW ---
def render_tasks():
    items = "".join(f"<li>{t['id']}: {t['title']}</li>" for t in tasks)
    return f"<html><body><ul>{items}</ul></body></html>"

# --- CONTROLLER / ROUTER ---
def handle(conn):
    # recv - recieve то есть читает БАЙТЫ из сокета и 4096 это максимальный размер
    raw = conn.recv(4096).decode()
    # \n — обычный перенос строки (Unix)
    # \r\n — перенос строки в HTTP (стандарт RFC)
    lines = raw.split("\r\n")
    # разбили првую строку на метод потом получили еще сам путь и так же _ тут мусор по типу заголовков HTTP версия
    method, path, _ = lines[0].split()
    # \r\n\r\n — это два переноса подряд, то есть пустая строка. В HTTP она отделяет заголовки от тела
    body = raw.split("\r\n\r\n", 1)[1] if "\r\n\r\n" in raw else ""

    if method == "GET" and path == "/tasks":
        html = render_tasks()
        resp = f"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: {len(html)}\r\n\r\n{html}"
        print(f"[{method}] {path} - 200 OK")
        
    elif method == "POST" and path == "/tasks":
        data = json.loads(body)
        task = create_task(data["title"])
        j = json.dumps(task)
        resp = f"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nContent-Length: {len(j)}\r\n\r\n{j}"
        print(f"[{method}] {path} - 201 Created")

    else:
        resp = "HTTP/1.1 404 Not Found\r\n\r\nNot Found"
        print(f"[{method}] {path} - 404 Not Found")

    conn.sendall(resp.encode())
    conn.close()

# --- SERVER ---
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('localhost', 8090))
server.listen(5)
print('Server is listening on port 8090...')

while True:
    conn, _ = server.accept()
    handle(conn)


# что именно и как передает http что бы понят как его парсить 