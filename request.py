class Request:
    def __init__(self, method, path, body, headers = None, params = None):
        self.method = method
        self.path = path
        self.headers = headers
        self.body = body
        self.params = params