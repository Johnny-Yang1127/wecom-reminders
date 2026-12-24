import datetime
import json
import os
import sys
import urllib.request
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Shanghai")
WEBHOOK = os.environ["WECOM_WEBHOOK"]
PATH = "reminders.json"

with open(PATH, encoding="utf-8") as f:
    data = json.load(f)

now = datetime.datetime.now(TZ)
changed = False

for r in data:
    if r.get("sent"):
        continue
    due = datetime.datetime.fromisoformat(r["at"])
    if due.tzinfo is None:
        due = due.replace(tzinfo=TZ)
    if due <= now:
        payload = {
            "msgtype": "text",
            "text": {"content": "提醒：" + r["text"]},
        }
        req = urllib.request.Request(
            WEBHOOK,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", "ignore")
            print("sent", r.get("id"), resp.status, body)
            if resp.status != 200 or '"errcode":0' not in body.replace(" ", ""):
                print("webhook returned error, will retry next run")
                continue
        r["sent"] = True
        r["sent_at"] = now.isoformat()
        changed = True

if changed:
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("reminders.json updated")
else:
    print("nothing due at", now.isoformat())
