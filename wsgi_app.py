from wsgiref.simple_server import make_server
from flask_app import app


# def app(environ, start_response):
#     # print(environ)
#     # Это функция которую ты вызываешь чтобы сказать серверу: "я готов отправить ответ, вот статус и заголовки".
#     # отправляет статус + заголовки

#     if environ['PATH_INFO'] == "/":
#         start_response('200 OK', [('Content-Type', 'text/plain')])
#         # отправляет тело
#         return [b'Hello from WSGI!']
#     elif environ['PATH_INFO'] == "/tasks":
#         start_response('200 OK', [('Content-Type', 'text/plain')])
#         return [b'This is all tasks']
#     else:
#         start_response('404 Not Found', [('Content-Type', 'text/plain')])
#         return [b'Not Found']



with make_server('localhost', 8091, app) as httpd:
    print('Serving on port 8091')
    httpd.serve_forever()
