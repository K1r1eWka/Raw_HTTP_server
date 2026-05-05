
import socket
import json
import threading
import time

from router import Router 
from request import Request

lock = threading.Lock()

router = Router()

GET = "GET"
POST = "POST"
PUT = "PUT"
DELETE = "DELETE"


# --- MODEL ---
tasks = []
next_id = 1

def create_task(request):
    global next_id
    data = json.loads(request.body)

    with lock:
        task = {"id": next_id, "title": data["title"]}
        tasks.append(task)
        next_id += 1
    j = json.dumps(task)

    print(f"[{POST}] /tasks - 201 Created")
    resp = f"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nContent-Length: {len(j)}\r\n\r\n{j}"
    return resp

def get_tasks(request): 
    html = render_tasks()
    body_bytes = html.encode()
    print(f"[{GET}] /tasks - 200 OK")
    resp = f"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: {len(body_bytes)}\r\n\r\n{html}"
    return resp

def update_task(request):
    task_id = int(request.params["id"])
    task = next((t for t in tasks if t["id"] == task_id), None)
    if not task:
        return "HTTP/1.1 404 Not Found\r\n\r\nNot Found"
    data = json.loads(request.body)
    with lock:
        task["title"] = data["title"]
        j = json.dumps(task)
    resp = f"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: {len(j)}\r\n\r\n{j}"
    return resp

def delete_task(request):
    task_id = int(request.params["id"])
    with lock:
        task = next((t for t in tasks if t["id"] == task_id), None)
        if not task:
            return "HTTP/1.1 404 Not Found\r\n\r\nNot Found"
        tasks.remove(task)
    return "HTTP/1.1 204 No Content\r\n\r\n"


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

    request = Request(method, path, body)
    

    # 2 variables because resolve method return 2 values handler and params
    handler, params = router.resolve(method, path)
    request.params = params
    if handler is None:
        resp = "HTTP/1.1 404 Not Found\r\n\r\nNot Found"
        print(f"[{method}] {path} - 404 Not Found")
    else: 
        resp = handler(request)


    conn.sendall(resp.encode())
    conn.close()


# --- SERVER ---
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('localhost', 8090))
server.listen(5)
print('Server is listening on port 8090...')


router.register("GET", "/tasks", get_tasks)
router.register("POST", "/tasks", create_task)
router.register("PUT", "/tasks/{id}", update_task)
router.register("DELETE", "/tasks/{id}", delete_task)


while True:
    conn, socket = server.accept()
    print(f"Socket: {socket}")
    # target is which function this thread will do and args is the arguments for that function
    t = threading.Thread(target=handle, args=(conn,))
    t.start()


# что именно и как передает http что бы понят как его парсить 