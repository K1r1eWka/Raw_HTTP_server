from fastapi import FastAPI

app = FastAPI()

tasks = [
    {"id": 1, "title": "купить молоко"},
    {"id": 2, "title": "написать код"},
]

@app.get("/tasks")
async def get_tasks():
    return tasks
