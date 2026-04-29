

import json

import urllib.request
from pymongo import MongoClient, UpdateOne
from pymongo.errors import BulkWriteError
import copy

#Configuration
MONGO_URI   = "mongodb://localhost:27017"   
DB_NAME     = "guide_to_tarkov"
MASTER_COL  = "tasks_master"
CLIENT_COL  = "tasks_client"
USER_COL    = "user_profile"
STORY_COL    = "story_chapters"



#API Link 
TARKOV_API  = "https://api.tarkov.dev/graphql"


#API Query
GQL_QUERY = """
{
  tasks(gameMode: regular, lang: en) {
    name
    kappaRequired
    taskImageLink
    trader {
      name
    }
    taskRequirements {
      task { id name }
    }
    objectives {
      maps { name }
      ... on TaskObjectiveBasic {
        id description optional type
      }
      ... on TaskObjectiveBuildItem {
        id
        attributes { name requirement { value } }
        description type
      }
      ... on TaskObjectiveExperience {
        id count description optional type
      }
      ... on TaskObjectiveExtract {
        id count description exitName exitStatus optional type zoneNames
      }
      ... on TaskObjectiveHideoutStation {
        id description optional stationLevel type
      }
      ... on TaskObjectiveItem {
        id count description dogTagLevel foundInRaid maxDurability minDurability optional type
      }
      ... on TaskObjectiveMark {
        id description optional type
      }
      ... on TaskObjectivePlayerLevel {
        id description optional playerLevel type
      }
      ... on TaskObjectiveQuestItem {
        id optional description count type
      }
      ... on TaskObjectiveShoot {
        id bodyParts count description optional shotType target
        targetNames timeFromHour timeUntilHour type zoneNames
      }
      ... on TaskObjectiveSkill {
        id description optional type
      }
      ... on TaskObjectiveTaskStatus {
        id description optional status type
      }
      ... on TaskObjectiveTraderLevel {
        id description level optional type
      }
      ... on TaskObjectiveTraderStanding {
        id compareMethod description optional type value
      }
      ... on TaskObjectiveUseItem {
        id compareMethod count description optional type zoneNames
      }
    }
  }
}
"""

#Internal helpers

def _get_db():
    client = MongoClient(MONGO_URI)
    return client[DB_NAME]


def _fetch_tasks_from_api() -> list[dict]:
    #Call the Tarkov GraphQL API and return the raw task list
    payload = json.dumps({"query": GQL_QUERY}).encode("utf-8")
    req = urllib.request.Request(
        TARKOV_API,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent":   "Mozilla/5.0 (compatible; GuideToTarkov/1.0)",
            "Accept":       "application/json",
        },
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["data"]["tasks"]


def _build_master_doc(task: dict) -> dict:
    #Puts raw api task into a document 
    doc = copy.deepcopy(task)
    doc["_id"] = task["name"]

    
    # Get the task requirments for other tqasks 
    prereqs = []
    for req in task.get("taskRequirements", []):
        req_task = req.get("task", {})
        if req_task.get("name"):
            prereqs.append(req_task["name"])
    doc["prerequisite_names"] = prereqs

    return doc


def _build_client_doc(task: dict) -> dict:
    doc = copy.deepcopy(task)
    doc["_id"] = task["name"]

    # Flatten prerequisite names
    prereqs = []
    for req in task.get("taskRequirements", []):
        req_task = req.get("task", {})
        if req_task.get("name"):
            prereqs.append(req_task["name"])
    doc["prerequisite_names"] = prereqs

    doc["status"] = "Locked" if prereqs else "Available"

    # For each objective that has a countable target add a current_count field so the user can edit it
    for obj in doc.get("objectives", []):
        if "count" in obj and obj["count"] is not None:
            obj["current_count"] = 0
        obj["completed"] = False

    return doc


# Tarkov API Fecting 
def seed_database(force: bool = False) -> tuple[int, int]:

    db = _get_db()
    tasks = _fetch_tasks_from_api()
    #Update and Insert master task list 
    master_ops = [
        UpdateOne(
            {"_id": t["name"]},
            {"$set": _build_master_doc(t)},
            upsert=True
        )
        for t in tasks
    ]
    master_result = db[MASTER_COL].bulk_write(master_ops, ordered=False)
    master_count  = master_result.upserted_count + master_result.modified_count

    # Keeps player data unles force = trues
    client_ops = []
    for t in tasks:
        client_doc = _build_client_doc(t)
        master_doc = _build_master_doc(t)

        
        if force == True:
            # Full replacement wipes player progress
            op = UpdateOne({"_id": t["name"]}, {"$set": client_doc}, upsert=True)
        else:
            # Only insert if the document doesn't exist yet
            op = UpdateOne({"_id": t["name"]}, {"$setOnInsert": client_doc}, upsert=True)
        client_ops.append(op)

    client_result = db[CLIENT_COL].bulk_write(client_ops, ordered=False)
    client_count  = client_result.upserted_count + client_result.modified_count
    # After seeding set unlock state based on existing player progress
    unlock_newly_available_tasks(db)
    return master_count, client_count


def get_all_client_tasks() -> list[dict]:
    #Return every task from the client collection
    db = _get_db()
    return list(db[CLIENT_COL].find())


def get_task(task_name: str) -> dict | None:
    #Fetch a single client task by name
    db = _get_db()
    return db[CLIENT_COL].find_one({"_id": task_name})

def get_task(task_name: str) -> dict | None:
    #Fetch a single client task by name
    db = _get_db()
    return db[CLIENT_COL].find_one({"_id": task_name})


def update_objective_progress(task_name: str, objective_id: str, current_count: int) -> bool:
    #Set the current_count for a specific objective inside a task.
    db = _get_db()
    result = db[CLIENT_COL].update_one(
        {"_id": task_name, "objectives.id": objective_id},
        {"$set": {"objectives.$.current_count": current_count}}
    )
    return result.modified_count > 0


def complete_story_chapter_node(task_name: str, objective_id: str) -> bool:

    db = _get_db() # Establishes DB     
    objective_id = int(objective_id)

    temp_doc = db[STORY_COL].find_one({"name": task_name})
    max_id = max(obj["id"] for obj in temp_doc["objectives"]) # Creates a doc and gets the max number of nodes in the story chapter 

    if (int(objective_id) > max_id or int(objective_id) < 0 ): # if the inputed value is not within the node ids then it just returns false 
        return False 

    result =db[STORY_COL].update_one(
        { "name": task_name, "objectives.id": objective_id},   # Updates the completed boolean under the node
        {"$set":{"objectives.$.completed": True }}
    )

    current_index_id = db[STORY_COL].find_one({"name": task_name}).get("current_id", 0) # gets out current index ID 
    count = 0 

    if(db[STORY_COL].find_one({ "name": task_name, "objectives": { "$elemMatch": {   "id": objective_id,"count": {"$exists": True},"current_count": {"$exists": True}}}})):
            count_doc = db[STORY_COL].find_one({"name": task_name},{"objectives": {"$elemMatch": {"id": objective_id}}}) 

            if count_doc and count_doc.get("objectives"):
             count = count_doc["objectives"][0].get("count")    # gets the value of count which is the max value of current count needed. 

             db[STORY_COL].update_one({"name": task_name, "objectives.id": objective_id},
                                 {"$set":{"objectives.$.current_count": count}})               # sets the values of CC to C
        
    current_index_id += 1. # Updates the index_id and writes it 
    db[STORY_COL].update_one(
        { "name": task_name},
        {"$set":{"current_id": current_index_id }}
    )

    next_id = int(objective_id) + 1
    db[STORY_COL].update_one(
        {"name": task_name, "objectives.id": next_id},
        {"$set": {"objectives.$.visible": True}}
    )
    
    return result.modified_count > 0
    

def reset_story_chapter_node(task_name: str, objective_id: str) -> bool:
    db = _get_db() # Establishes DB 
    objective_id = int(objective_id)


    temp_doc = db[STORY_COL].find_one({"name": task_name})
    max_id = max(obj["id"] for obj in temp_doc["objectives"]) # Creates a doc and gets the max number of nodes in the story chapter 

    if (int(objective_id) > max_id or int(objective_id) < 0 ): # if the inputed value is not within the node ids then it just returns false 
        return False 

    result =db[STORY_COL].update_one(
        { "name": task_name, "objectives.id": objective_id},   # Updates the completed boolean under the node
        {"$set":{"objectives.$.completed": False }}
    )

    current_index_id = db[STORY_COL].find_one({"name": task_name}).get("current_id", 0) # gets out current index ID 

    if(db[STORY_COL].find_one({ "name": task_name, "objectives": { "$elemMatch": {   "id": objective_id,"count": {"$exists": True},"current_count": {"$exists": True}}}})):
            count_doc = db[STORY_COL].find_one({"name": task_name},{"objectives": {"$elemMatch": {"id": objective_id}}}) 

            if count_doc and count_doc.get("objectives"):
             db[STORY_COL].update_one({"name": task_name, "objectives.id": objective_id},
                                 {"$set":{"objectives.$.current_count": 0}})               # sets the values of CC to C
        
    current_index_id -= 1. # Updates the index_id and writes it 
    db[STORY_COL].update_one(
        { "name": task_name},
        {"$set":{"current_id": current_index_id }}
    )


    next_id = int(objective_id) + 1
    db[STORY_COL].update_one(
        {"name": task_name, "objectives.id": next_id},
        {"$set": {"objectives.$.visible": False}}
    )
    
    return result.modified_count > 0

# Dammit why didnt i think to make helpers earlier t-t thats 2 hours not used efficiently  

def get_story_chapter(chapter_name: str) -> dict | None: # Helper to get the story chapter 
    db = _get_db()
    return db[STORY_COL].find_one({"name": chapter_name})

def save_story_node_progress(chapter_name: str, node_id: int, current_count: int) -> bool:
    db = _get_db()
    result = db[STORY_COL].update_one(
        {
            "name": chapter_name,
            "objectives": {
                "$elemMatch": {
                    "id": node_id,
                    "current_count": {"$exists": True}
                }
            }
        },
        {"$set": {"objectives.$.current_count": current_count}}
    )
    return result.modified_count > 0

def complete_task(task_name: str) -> bool:
    #Mark a task as Completed and mark all its objrctives as completed then unlock any tasks whose prerequisites are now filled 
    db = _get_db()
    result = db[CLIENT_COL].update_one(
        {"_id": task_name},
        {
            "$set": {
                "status": "Completed",
                "objectives.$[].completed": True
            }
        }
    )
    if result.modified_count > 0:
        unlock_newly_available_tasks(db)
        return True
    return False


def reset_task(task_name: str) -> bool:
    #Mark a task as Completed and mark all its objrctives as completed then unlock any tasks whose prerequisites are now filled 
    db = _get_db()
    result = db[CLIENT_COL].update_one(
        {"_id": task_name},
        {
            "$set": {
                "status": "Available",
                "objectives.$[].completed": False
            }
        }
    )
    if result.modified_count > 0:
        unlock_newly_available_tasks(db)
        return True
    return False




def unlock_newly_available_tasks(db=None) -> list:
    if db is None:
        db = _get_db()
    completed = {
        doc["_id"]
        for doc in db[CLIENT_COL].find({"status": "Completed"}, {"_id": 1})
    }
    locked_with_prereqs = list(db[CLIENT_COL].find(
        {"status": "Locked", "prerequisite_names": {"$exists": True, "$ne": []}}
    ))
    newly_unlocked = []
    for task in locked_with_prereqs:
        prereqs = task.get("prerequisite_names", [])
        if all(p in completed for p in prereqs):
            db[CLIENT_COL].update_one(
                {"_id": task["_id"]},
                {"$set": {"status": "Available"}}
            )
            newly_unlocked.append(task["_id"])
    return newly_unlocked


def get_visible_tasks() -> list:
    #Return only tasks the player should currently see locked tasks are hidden until unlocked
    db = _get_db()
    return list(db[CLIENT_COL].find({"status": {"$in": ["Available", "Completed"]}}))


def set_task_status(task_name: str, status: str) -> bool:
    #Set status of the task 
    db = _get_db()
    result = db[CLIENT_COL].update_one(
        {"_id": task_name},
        {"$set": {"status": status}}
    )
    return result.modified_count > 0


def get_stats() -> dict:
    #Stats for the progress bars 
    db = _get_db()
    total_tasks      = db[CLIENT_COL].count_documents({})
    completed_tasks  = db[CLIENT_COL].count_documents({"status": "Completed"})
    kappa_tasks      = db[CLIENT_COL].count_documents({"kappaRequired": True})
    kappa_completed  = db[CLIENT_COL].count_documents({"kappaRequired": True, "status": "Completed"})

    story = db[STORY_COL].find_one({"name": "Tour"})
    total_nodes = len(story["objectives"])
    nodes_completed = sum(1 for obj in story["objectives"] if obj["completed"] == True)

    #Count objectives
    pipeline = [
        {"$unwind": "$objectives"},
        {"$group": {
            "_id": None,
            "total":     {"$sum": 1},
            "completed": {"$sum": {"$cond": [{"$eq": ["$objectives.completed", True]}, 1, 0]}}
        }}
    ]
    obj_agg = list(db[CLIENT_COL].aggregate(pipeline))
    total_obj     = obj_agg[0]["total"]     if obj_agg else 0
    completed_obj = obj_agg[0]["completed"] if obj_agg else 0

    return {
        "total_tasks":      total_tasks,
        "completed_tasks":  completed_tasks,
        "kappa_tasks":      kappa_tasks,
        "kappa_completed":  kappa_completed,
        "total_objectives": total_obj,
        "completed_objectives": completed_obj,
        "total_nodes": total_nodes,
        "completed_nodes": nodes_completed
    }


#User profile
#List of traders 
TRADERS = ["Prapor", "Therapist", "Skier", "Peacekeeper", "Mechanic", "Ragman", "Jaeger", "Lightkeeper", "Ref"]

#List of endings.
ENDINGS = {
    1: "The Survivor",
    2: "The Savior",
    3: "The Fallen",
    4: "The Debtor",
}

GAMEEDITIONS = {
    1: "Standard Edition",
    2: "Left Behind Edition",
    3: "Prepare for Escape",
    4: "Edge Of Darkness Edition",
    5: "Unheard Edition",
    6: "EOD Upgrade to Unheard Edition"
}

#A Default page ofthe ruser 
DEFAULT_USER = {
    "_id":        "client",           # single — only one user doc
    "username":   "",
    "level":      1,
    "faction":    "USEC",             # USEC or BEAR
    "prestige":   0,                  # 0 = no prestige increments increases by user
    "ending":     1,                  # 1-4 matching ENDINGS mentioned above
    "traders": {t: 1 for t in TRADERS},   # loyalty level 1-4 per trader
    "edition": "Standard",
}

# Fetches the user information as a document or makes one for the first time 
def get_user() -> dict:

    db = _get_db()
    doc = db[USER_COL].find_one({"_id": "client"})
    if doc is None:
        db[USER_COL].insert_one(DEFAULT_USER.copy())
        doc = db[USER_COL].find_one({"_id": "client"})
    return doc



#Saves the data of the user 
def save_user(
    username:  str,
    level:     int,
    faction:   str,
    prestige:  int,
    ending:    int,
    traders:   dict,
    edition:   str,
) -> bool:

    db = _get_db()
    result = db[USER_COL].update_one(
        {"_id": "client"},
        {"$set": {
            "username": username,
            "level":    max(1, min(int(level), 79)),
            "faction":  faction if faction in ("USEC", "BEAR") else "USEC",
            "prestige": max(0, int(prestige)),
            "ending":   max(1, min(int(ending), 4)),
            "traders":  {t: max(1, min(int(traders.get(t, 1)), 4)) for t in TRADERS},
            "edition":  edition 
        }},
        upsert=True,
    )
    return result.acknowledged
