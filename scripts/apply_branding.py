#!/usr/bin/env python3
"""Apply the minimal HowGram identity overlay to a clean exteraGram checkout."""
from pathlib import Path
import json
import re

root = Path.cwd()
props = root / "gradle.properties"
text = props.read_text(encoding="utf-8")
text, count = re.subn(r"(?m)^APP_PACKAGE=.*$", "APP_PACKAGE=com.howgram.android", text)
if count != 1:
    raise SystemExit("Could not safely locate APP_PACKAGE in gradle.properties")
props.write_text(text, encoding="utf-8")

name_file = root / "TMessagesProj/src/main/res/values/extera.xml"
xml = name_file.read_text(encoding="utf-8")
xml, count = re.subn(
    r'(<string\s+name="exteraAppName"[^>]*>).*?(</string>)',
    r'\1HowGram\2',
    xml,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely locate exteraAppName in extera.xml")
name_file.write_text(xml, encoding="utf-8")

google_services = root / "TMessagesProj/google-services.json"
config = json.loads(google_services.read_text(encoding="utf-8"))
updated = 0
for client in config.get("client", []):
    android_info = client.get("client_info", {}).get("android_client_info", {})
    if android_info.get("package_name") == "com.exteragram.messenger":
        android_info["package_name"] = "com.howgram.android"
        updated += 1
if updated == 0:
    raise SystemExit("Could not safely locate exteraGram package in google-services.json")
google_services.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

print("Applied HowGram application ID, display name, and Google Services package.")
