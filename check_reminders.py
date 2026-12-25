import datetime
import json
import os
import smtplib
import ssl
import urllib.request
from email.header import Header
from email.mime.text import MIMEText
from email.utils import formataddr
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Shanghai")
WEBHOOK = os.environ.get("WECOM_WEBHOOK", "").strip()
MAIL_USER = os.environ.get("QQ_SMTP_USER", "").strip()   # 例如 123456@qq.com
MAIL_AUTH = os.environ.get("QQ_SMTP_AUTH", "").strip()   # QQ邮箱 SMTP 授权码（16位）
MAIL_ENABLED = bool(MAIL_USER and MAIL_AUTH)
PATH = "reminders.json"


def send_wecom(text):
    if not WEBHOOK:
        print("WECOM_WEBHOOK 未配置，跳过企业微信渠道")
        return False
    payload = {"msgtype": "text", "text": {"content": "提醒：" + text}}
    req = urllib.request.Request(
        WEBHOOK,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", "ignore")
            print("wecom", resp.status, body)
            return resp.status == 200 and '"errcode":0' in body.replace(" ", "")
    except Exception as e:
        print("wecom error:", repr(e))
        return False


def send_mail(text):
    if not MAIL_ENABLED:
        return False
    subject = "提醒：" + text
    body = text + "\n\n—— WorkBuddy 云端提醒 " + datetime.datetime.now(TZ).strftime("%Y-%m-%d %H:%M")
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = formataddr((str(Header("WorkBuddy提醒", "utf-8")), MAIL_USER))
    msg["To"] = MAIL_USER
    try:
        ctx = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.qq.com", 465, context=ctx, timeout=25) as s:
            s.login(MAIL_USER, MAIL_AUTH)
            s.sendmail(MAIL_USER, [MAIL_USER], msg.as_string())
        print("mail sent to", MAIL_USER)
        return True
    except Exception as e:
        print("mail error:", repr(e))
        return False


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
    if due > now:
        continue

    ok_all = True
    if not r.get("sent_wecom"):
        if send_wecom(r["text"]):
            r["sent_wecom"] = True
            changed = True
        else:
            ok_all = False
    if MAIL_ENABLED and not r.get("sent_mail"):
        if send_mail(r["text"]):
            r["sent_mail"] = True
            changed = True
        else:
            ok_all = False

    if ok_all:
        r["sent"] = True
        r["sent_at"] = now.isoformat()
        changed = True
        print("sent", r.get("id"))

if changed:
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("reminders.json updated")
else:
    print("nothing due at", now.isoformat())
