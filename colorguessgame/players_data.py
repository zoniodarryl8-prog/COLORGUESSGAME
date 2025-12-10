import json
import os

DATA_FILE = "players.json"
players_data = {}
global_high_score = {"player": None, "score": 0}
DIFFICULTIES = ["Easy", "Intermediate", "Hard"]


# LOAD/SAVE FUNCTIONS
def load_data():
    global players_data
    global global_high_score
    if not os.path.exists(DATA_FILE):
        players_data = {}
        global_high_score = {"player": None, "score": 0}
        return

    try:
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
            players_data = data.get("players", {})
            global_high_score = data.get("global_high_score", {"player": None, "score": 0})

            # Migration/Ensuring difficulty structure exists
            for player, p_data in players_data.items():
                hs = p_data.get("high_score", {})
                for d in DIFFICULTIES:
                    if d not in hs:
                        hs[d] = 0
                p_data["high_score"] = hs

    except (json.JSONDecodeError, FileNotFoundError):
        players_data = {}
        global_high_score = {"player": None, "score": 0}


def save_data():
    data = {
        "players": players_data,
        "global_high_score": global_high_score
    }
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"Error saving data: {e}")


#  UPDATE FUNCTIONS
def update_player(username, round_details, current_score, difficulty):
    if username not in players_data:
        players_data[username] = {"high_score": {d: 0 for d in DIFFICULTIES}, "rounds": []}

    players_data[username]["rounds"].append(round_details)

    current_high = players_data[username]["high_score"].get(difficulty, 0)
    if current_score > current_high:
        players_data[username]["high_score"][difficulty] = current_score


def update_global_high(username, overall_score):
    global global_high_score
    if overall_score > global_high_score["score"]:
        global_high_score["score"] = overall_score
        global_high_score["player"] = username


load_data()