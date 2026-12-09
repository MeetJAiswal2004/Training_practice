import logging
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

LOG_FILE = Path(__file__).with_name("app_todo.log")  # Save logs in app.log beside this file

logger = logging.getLogger("todoapp")  # Create/get a named logger for this app
logger.setLevel(logging.INFO)  # Capture INFO and higher logs (INFO, WARNING, ERROR)
logger.propagate = False  # Stop logs from bubbling to root/uvicorn (avoids duplicates)
if not logger.handlers:  # Attach handlers once (prevents duplicates on --reload)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")  # Log line format
    stream_handler = logging.StreamHandler()  # Send logs to terminal/console
    stream_handler.setFormatter(formatter)  # Apply format to console logs
    file_handler = logging.FileHandler(LOG_FILE)  # Send logs to app.log file
    file_handler.setFormatter(formatter)  # Apply format to file logs
    logger.addHandler(stream_handler)  # Register console handler on logger
    logger.addHandler(file_handler)  # Register file handler on logger

app = FastAPI()

class Todo(BaseModel):
    todo_id :int
    todo : str
    confirm : bool

class Partial_todo(BaseModel):
    todo : str | None = None
    confirm : bool | None = None


todos = []

@app.get("/")
def home():
    logger.info("Home endpoint accessed")
    return "welcome to todo list"

@app.post("/todos")
def create_todo(todo : Todo):
    todos.append(todo)
    logger.info("Todo created: todo_id=%s", todo.todo_id)
    return {
        "message": "todo added successfuly",
        "todo" : todo
    }

def all_todos():
    logger.info("Fetched all todos: count=%d", len(todos))
    return todos

def single_todo(todo_id:int):
    for todo in todos:
        if todo.todo_id == todo_id:
            logger.info("Fetched todo: todo_id=%s", todo_id)
            return todo
    logger.warning("Todo not found (GET): todo_id=%s", todo_id)
    raise HTTPException(status_code = 404, detail = "todo not found")

@app.get("/todos")
def get_todo(todo_id : int | None = None):
    if todo_id is None:
        return all_todos()
    return single_todo(todo_id)


@app.put("/todos/{todo_id}")
def update_todo(todo_id : int, update : Todo):
    for index, todo in enumerate(todos):
        if todo.todo_id == todo_id:
            todos[index] = update
            logger.info("Todo updated (PUT): todo_id=%s", todo_id)
            return {
                "message" : "todo update successfully",
                "updated todo" : update
            }
    logger.warning("Todo not found (PUT): todo_id=%s", todo_id)
    raise HTTPException(status_code = 404, detail= "todo not found")

@app.delete("/todos/{todo_id}")
def delete_todo(todo_id : int):
    for index, todo in enumerate(todos):
        if todo.todo_id == todo_id:
            todos.pop(index)
            logger.info("Todo deleted: todo_id=%s", todo_id)
            return {
                "message" : "todo deleted successfully"
            }
    logger.warning("Todo not found (DELETE): todo_id=%s", todo_id)
    raise HTTPException(status_code = 404, detail= "todo not found")

@app.patch("/todos/{todo_id}")
def partial_update(todo_id: int, patch_todo: Partial_todo):
    for index, todo in enumerate(todos):
        if todo.todo_id == todo_id:
            updates = patch_todo.model_dump(exclude_unset=True)
            todos[index] = todo.model_copy(update=updates)
            logger.info("Todo patched (PATCH): todo_id=%s fields=%s", todo_id, list(updates.keys()))
            return {
                "message": "todo updated partially",
                "partial_todo": todos[index],
            }
    logger.warning("Todo not found (PATCH): todo_id=%s", todo_id)
    raise HTTPException(status_code=404, detail="todo not found")

#  {
#     "todo_id": 1,
#     "todo": "practice fastapi",
#     "confirm": true
#   },
#   {
#     "todo_id": 2,
#     "todo": "practice github",
#     "confirm": true
#   },
#   {
#     "todo_id": 3,
#     "todo": "practice python core",
#     "confirm": true
#   }