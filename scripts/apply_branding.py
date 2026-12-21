#!/usr/bin/env python3
"""Apply HowGram identity and user-facing branding to the upstream checkout."""
from pathlib import Path
import json
import re
import shutil

root = Path.cwd()

def replace_once(path: Path, pattern: str, replacement: str, label: str, flags=0):
    source = path.read_text(encoding="utf-8")
    updated, count = re.subn(pattern, replacement, source, count=1, flags=flags)
    if count != 1:
        raise SystemExit(f"Could not safely apply {label} in {path}")
    path.write_text(updated, encoding="utf-8")

# Package identity.
props = root / "gradle.properties"
replace_once(props, r"(?m)^APP_PACKAGE=.*$", "APP_PACKAGE=com.howgram.android", "application ID")
replace_once(props, r"(?m)^APP_VERSION_NAME=.*$", "APP_VERSION_NAME=1.0.2", "version name")

# Main app name and settings title.
name_file = root / "TMessagesProj/src/main/res/values/extera.xml"
replace_once(
    name_file,
    r'(<string\s+name="exteraAppName"[^>]*>).*?(</string>)',
    r'\1HowGram\2',
    "app display name",
)
replace_once(
    name_file,
    r'(<string\s+name="Preferences"[^>]*>).*?(</string>)',
    r'\1HowGram Settings\2',
    "settings title",
)

# Remove upstream brand names from user-facing resource text while keeping
# resource identifiers and source/license notices intact.
resource_root = root / "TMessagesProj/src/main/res"
for xml_file in resource_root.glob("values*/*.xml"):
    source = xml_file.read_text(encoding="utf-8")
    updated = re.sub(r"(?i)exteraGram", "HowGram", source)
    if updated != source:
        xml_file.write_text(updated, encoding="utf-8")

# The upstream preferences page currently contains a community card and links
# branded with the upstream name. Keep the functional settings categories only.
preferences = root / "TMessagesProj/src/main/java/com/exteragram/messenger/preferences/MainPreferencesActivity.kt"
source = preferences.read_text(encoding="utf-8")
source, count = re.subn(
    r"(?ms)^        items\.add\(UItem\.asHeader\(getString\(R\.string\.Links\)\)\).*?^        items\.add\(UItem\.asShadow\(\)\)\n",
    "",
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely remove upstream community/link section from preferences")
source, count = re.subn(
    r"(?ms)^        OTHER_CATEGORY,\n        CHANNEL,\n        FORUM,\n        CROWDIN,\n        COMMUNITY,\n        SOURCE_CODE;?",
    "        OTHER_CATEGORY;",
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely remove upstream link menu identifiers")
source = re.sub(
    r"(?m)^            PreferenceItem\.(?:CHANNEL|FORUM|COMMUNITY|CROWDIN|SOURCE_CODE) ->.*\n",
    "",
    source,
)
preferences.write_text(source, encoding="utf-8")

# Match Firebase's Android package to the HowGram application ID.
google_services = root / "TMessagesProj/google-services.json"
config = json.loads(google_services.read_text(encoding="utf-8"))
updated = 0
for client in config.get("client", []):
    android_info = client.get("client_info", {}).get("android_client_info", {})
    if android_info.get("package_name") == "com.exteragram.messenger":
        android_info["package_name"] = "com.howgram.android"
        updated += 1
if updated == 0:
    raise SystemExit("Could not safely locate upstream package in google-services.json")
google_services.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

# Use the HowGram artwork for every adaptive launcher density.
icon_source = Path("../howgram-overlay/assets/howgram-icon.webp")
if not icon_source.is_file():
    raise SystemExit(f"HowGram icon asset not found: {icon_source}")
for density in ("mipmap-mdpi", "mipmap-hdpi", "mipmap-xhdpi", "mipmap-xxhdpi", "mipmap-xxxhdpi"):
    icon_target = root / "TMessagesProj/src/main/res-appicons" / density / "ic_launcher_foreground.webp"
    if not icon_target.is_file():
        raise SystemExit(f"Could not locate launcher foreground resource: {icon_target}")
    shutil.copyfile(icon_source, icon_target)

print("Applied HowGram name, version 1.0.2, settings cleanup, package identity, and launcher icon.")
