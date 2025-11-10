import datetime
import json

def save_drive(drive, data):
    # date = datetime.datetime.now()
    with open(f"data/{drive[0]}.json", "w") as f:
        json.dump(data, f)

def load_drive(drive):
    try:
        with open(f"data/{drive[0]}.json") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
