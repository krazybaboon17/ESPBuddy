from flask import Flask, request
import requests
from datetime import datetime
app = Flask(__name__)

@app.route("/gh")
def gh():
    user = request.args.get("user")
    print(user, repr(user), flush = True)
    if not user:
        return {"commits": 0, "latestRepo": None}
    events = requests.get("https://api.github.com/users/" + user + "/events/public").json()
    commits = 0
    latestRepo = None
    for e in events[:3]:
        print(e["type"], e["created_at"], e["repo"]["name"])
    print("events count" + str(len(events)), flush = True)
    today = datetime.utcnow().strftime("%Y-%m-%d")
    for event in events:
        if event["type"] == "PushEvent" and event["created_at"].startswith(today):
            commits += len(event["payload"]["commits"])
            if latestRepo is None:
                latestRepo = event["repo"]["name"].split("/")[1]
    print("latestRepo: " + str(latestRepo), flush = True)
    return {
        "commits": commits,
        "latestRepo": latestRepo
    }
@app.after_request
def add_header(r):
    r.headers["Connection"] = "close"
    return r
app.run(host="0.0.0.0", port=5001)

