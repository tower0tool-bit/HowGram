#!/usr/bin/env python3
"""Apply the minimal HowGram identity overlay to a clean exteraGram checkout."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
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

print("Applied HowGram application ID and display name.")
