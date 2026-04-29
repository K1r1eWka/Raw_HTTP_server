class Router:
    def __init__(self):
        self.routes = {}

    def register(self, method, path, handler):
        self.routes[(method, path)] = handler

    def resolve(self, method, path):
        path_parts = path.split("/")
        equal = False
        params = {}
        for route in self.routes:
            route_path_parts = route[1].split("/")
            if len(route_path_parts) != len(path_parts):
                continue
            route_method = route[0]
            if route_method != method:
                continue

            for i in range(len(route_path_parts)):
                if route_path_parts[i] == path_parts[i] or (route_path_parts[i].startswith("{") and route_path_parts[i].endswith("}")):
                    equal = True
                else:
                    equal = False
                    break
                if route_path_parts[i].startswith("{") and route_path_parts[i].endswith("}"):
                    params[route_path_parts[i][1:-1]] = path_parts[i]
            if equal:
                return (self.routes[route], params)

        return (self.routes.get((method, path)), params)
    

# # test
# router = Router()

# def get_tasks(): 
#     pass
# def delete_task(): 
#     pass

# router.register("GET", "/tasks", get_tasks)
# router.register("DELETE", "/tasks/{id}", delete_task)

# print(router.resolve("GET", "/tasks"))           # → (<function get_tasks>, {})
# print(router.resolve("DELETE", "/tasks/42"))     # → (<function delete_task>, {"id": "42"})
# print(router.resolve("GET", "/tasks/99"))        # → (None, {})


