import logging
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

LOG_FILE = Path(__file__).with_name("app.log")  # Save logs in app.log beside this file

logger = logging.getLogger("shortpro")  # Create/get a named logger for this app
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

data = []

class User(BaseModel):
    user_id : int
    name : str
    age : int 
    city :str | None = None
    is_salaried : bool

class UserUpdate(BaseModel):
    name : str | None = None
    age : int | None = None
    city : str | None = None
    is_salaried : bool | None = None


@app.get("/")
def home():
    logger.info("Home endpoint accessed")
    return "welcome to the home"

@app.post("/users")
def create_users(user : User):
    #data.append(user)
    data.append(user.model_dump())
    logger.info("User created: user_id=%s", user.user_id)
    return {
        "message":"user created successfully",
        "user":user
    }

# {
#     "user_id": 2,
#     "name": "dev",
#     "age": 24,
#     "city": "burhanpur",
#     "is_salaried": true
#   },
#   {
#     "user_id": 1,
#     "name": "meet",
#     "age": 22,
#     "city": "burhanpur",
#     "is_salaried": true
#   },
#   {
#     "user_id": 3,
#     "name": "Raj",
#     "age": 20,
#     "city": "ujjain",
#     "is_salaried": false
#   }

# functionality 1
def all_users():
    logger.info("Fetched all users: count=%d", len(data))
    return data

# functionality 2
def single_user(user_id: int):
    for single in data:
        # if single.user_id == user_id:  ## Pydantic models expose fields as attributes, so dot notation works.
        if single["user_id"] == user_id:  ## If you ever want to store dicts you have to use model dump()
            logger.info("Fetched user: user_id=%s", user_id)
            return single
    logger.warning("User not found (GET): user_id=%s", user_id)
    raise HTTPException(status_code=404, detail="User not found")

# we fetch both the functionality by calling them according to use
@app.get("/users")
def user_fetch(user_id: int | None = None):
    if user_id is None:
        return all_users()
    return single_user(user_id)


@app.put("/users/{user_id}")
def update_user(user_id : int,update : User):
    for index,single in enumerate(data):
        if single["user_id"] == user_id:
            data[index] = update.model_dump()
            logger.info("User updated (PUT): user_id=%s", user_id)
            return {
                 "message":"user updated successfully",
                 "update user" :  update 
            }
    logger.warning("User not found (PUT): user_id=%s", user_id)
    raise HTTPException(status_code = 401, detail = "user not found")


@app.delete("/users/{user_id}")
def remove_user(user_id : int):
    for index,single in enumerate(data):
        if single["user_id"] == user_id:
            data.pop(index)
            logger.info("User deleted: user_id=%s", user_id)
            return {
                "message" : "user deleted successfully"
            }
    logger.warning("User not found (DELETE): user_id=%s", user_id)
    raise HTTPException(status_code = 404, detail = "user not found")


@app.patch("/users/{user_id}")
def patch_user(user_id: int, update: UserUpdate):
    for single in data:
        if single["user_id"] == user_id:
            updates = update.model_dump(exclude_unset=True)
            single.update(updates)
            logger.info("User patched (PATCH): user_id=%s fields=%s", user_id, list(updates.keys()))
            return {
                "message": "user partially updated",
                "updated_user": single
            }
    logger.warning("User not found (PATCH): user_id=%s", user_id)
    raise HTTPException(status_code=404, detail="user not found")
