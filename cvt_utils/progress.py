
from enum import Enum, unique
import time
from helper.logging import Logger
from modules.api import api
import threading

logger = Logger("CVT")
lock = threading.Lock()

@unique
class CvtStatus(Enum):
    Queued = "Queued"
    Processing = "Processing"
    Finished = "Finished"
    Failed = "Failed"

tasks_info = {}

def add_task(id_job, params = None):
    if id_job in tasks_info:
        logger.warning(f"Task {id_job} already exists")
    if len(tasks_info) > 100:
        tasks_info.pop(list(tasks_info.keys())[0])
        
    tasks_info[id_job] = {
        "status": CvtStatus.Queued,
        "cancelled": False,
        "progress": 0,
        "result": None,
        "inputsinfo": params,
        "start_time": None,
        "end_time": None
    }

def update_task(task_id, status=None, progress=-1, cancelled=False, result=None):
    with lock:
        if task_id not in tasks_info:
            logger.error(f"Task {task_id} not found")
            return
        if status is not None:
            tasks_info[task_id]["status"] = status
        if progress >= 0:
            tasks_info[task_id]["progress"] = progress
        if result is not None:
            tasks_info[task_id]["result"] = result
        if status == CvtStatus.Processing:
            tasks_info[task_id]["start_time"] = time.time()
        elif status == CvtStatus.Finished or status == CvtStatus.Failed:
            tasks_info[task_id]["end_time"] = time.time()
        if cancelled:
            tasks_info[task_id]["cancelled"] = True

def get_task(task_id):
    if task_id not in tasks_info:
        logger.error(f"Task {task_id} not found")
        return None
    return tasks_info[task_id]

def cancel_task(task_id):
    update_task(task_id, cancelled=True)
    return get_task(task_id)

def is_task_cancelled(task_id):
    return get_task(task_id)["cancelled"] == True