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

# Replace the upstream preferences screen with a clean HowGram settings screen.
# Keep the original source header/license and preserve all actual settings categories.
preferences = root / "TMessagesProj/src/main/java/com/exteragram/messenger/preferences/MainPreferencesActivity.kt"
original = preferences.read_text(encoding="utf-8")
header = original[:original.index("package com.exteragram.messenger.preferences")]
package_and_class = '''package com.exteragram.messenger.preferences

import android.content.Context
import android.view.HapticFeedbackConstants
import android.view.View
import com.exteragram.messenger.plugins.PluginsController
import com.exteragram.messenger.plugins.ui.PluginsActivity
import com.exteragram.messenger.preferences.appearance.AppearancePreferencesActivity
import com.exteragram.messenger.preferences.chats.ChatsPreferencesActivity
import com.exteragram.messenger.preferences.components.HeaderSettingsCell
import com.exteragram.messenger.useSystemIconShape
import com.exteragram.messenger.utils.addIf
import com.exteragram.messenger.utils.system.VibratorUtils
import org.telegram.messenger.AndroidUtilities
import org.telegram.messenger.BuildVars
import org.telegram.messenger.LocaleController.getString
import org.telegram.messenger.R
import org.telegram.ui.ActionBar.ActionBar
import org.telegram.ui.Components.UItem
import org.telegram.ui.Components.UniversalAdapter
import org.telegram.ui.LaunchActivity
import java.util.ArrayList

class MainPreferencesActivity : BasePreferencesActivity() {

    enum class PreferenceItem {
        HEADER_CELL, GENERAL_CATEGORY, APPEARANCE_CATEGORY, CHATS_CATEGORY, PLUGINS_CATEGORY, OTHER_CATEGORY;
        val id: Int = ordinal + 1
    }

    private lateinit var headerSettingsCell: HeaderSettingsCell

    override fun getTitle(): String = getString(R.string.Preferences)
    override fun needHideTitle(): Boolean = true

    override fun createView(context: Context): View {
        headerSettingsCell = HeaderSettingsCell(context)
        fragmentView = super.createView(context)
        if (parentLayout?.isRightLayout == true) actionBar.setBackButtonImage(R.drawable.ic_ab_close)
        return fragmentView
    }

    override fun fillItems(items: ArrayList<UItem>, adapter: UniversalAdapter) {
        items.add(UItem.asCustomShadow(headerSettingsCell, 198).setId(PreferenceItem.HEADER_CELL.id))
        items.add(UItem.asHeader(getString(R.string.Categories)))
        items.add(uButton(PreferenceItem.GENERAL_CATEGORY, getString(R.string.General), R.drawable.msg_media, linkAlias = "general"))
        items.add(uButton(PreferenceItem.APPEARANCE_CATEGORY, getString(R.string.Appearance), R.drawable.msg_theme, linkAlias = "appearance"))
        items.add(uButton(PreferenceItem.CHATS_CATEGORY, getString(R.string.SearchAllChatsShort), R.drawable.msg_discussion, linkAlias = "chats"))
        items.addIf(PluginsController.isPluginEngineSupported(), uButton(PreferenceItem.PLUGINS_CATEGORY, getString(R.string.Plugins), R.drawable.msg_plugins, linkAlias = "plugins"))
        items.add(uButton(PreferenceItem.OTHER_CATEGORY, getString(R.string.LocalOther), R.drawable.msg_fave, linkAlias = "other"))
        items.add(UItem.asShadow())
    }

    override fun onClick(item: UItem, view: View, position: Int, x: Float, y: Float) {
        when (item.id) {
            PreferenceItem.GENERAL_CATEGORY.id -> presentFragment(GeneralPreferencesActivity())
            PreferenceItem.APPEARANCE_CATEGORY.id -> presentFragment(AppearancePreferencesActivity())
            PreferenceItem.CHATS_CATEGORY.id -> presentFragment(ChatsPreferencesActivity())
            PreferenceItem.PLUGINS_CATEGORY.id -> presentFragment(PluginsActivity())
            PreferenceItem.OTHER_CATEGORY.id -> presentFragment(OtherPreferencesActivity())
            PreferenceItem.HEADER_CELL.id -> if (!BuildVars.PM_BUILD) (parentActivity as? LaunchActivity)?.checkAppUpdate(true)
        }
    }

    override fun onLongClick(item: UItem, view: View, position: Int, x: Float, y: Float): Boolean {
        if (item.id != PreferenceItem.HEADER_CELL.id) return super.onLongClick(item, view, position, x, y)
        useSystemIconShape = !useSystemIconShape
        view.performHapticFeedback(VibratorUtils.getType(HapticFeedbackConstants.KEYBOARD_TAP), HapticFeedbackConstants.FLAG_IGNORE_VIEW_SETTING)
        view.invalidate()
        return true
    }

    override fun getListTopPadding(topInset: Int): Int =
        topInset + ActionBar.getCurrentActionBarHeight() - AndroidUtilities.dp(20f)
}
'''
preferences.write_text(header + package_and_class, encoding="utf-8")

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
