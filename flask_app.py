from flask import Flask, jsonify, request

app = Flask(__name__)

tasks = [
    {"id": 1, "title": "купить молоко"},
    {"id": 2, "title": "написать код"},
]

@app.route("/tasks", methods=["GET"])
def get_tasks():
    return jsonify(tasks)


# if __name__ == "__main__":
#     app.run(port=8092, debug=True)
