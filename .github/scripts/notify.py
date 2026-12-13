"""Sends a data-only FCM message to topic 'updates' with the new version number. No personal data."""
import json, os, sys
import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request

raw = os.environ.get("FCM_SERVICE_ACCOUNT", "").strip()
if not raw:
    sys.exit("Secret FCM_SERVICE_ACCOUNT is missing (see SETUP.md, Part I).")
info = json.loads(raw)
creds = service_account.Credentials.from_service_account_info(
    info, scopes=["https://www.googleapis.com/auth/firebase.messaging"])
creds.refresh(Request())

latest = json.load(open("latest.json", encoding="utf-8"))
msg = {"message": {
    "topic": "updates",
    "data": {"type": "update", "version": str(latest["version"]), "versionCode": str(latest["versionCode"])},
    "android": {"priority": "high", "ttl": "604800s"},
}}
r = requests.post(
    f"https://fcm.googleapis.com/v1/projects/{info['project_id']}/messages:send",
    headers={"Authorization": f"Bearer {creds.token}"}, json=msg, timeout=30)
print(r.status_code, r.text[:300])
r.raise_for_status()
