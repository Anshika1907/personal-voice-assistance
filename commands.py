import asyncio
import datetime
import glob
import json
import os
import subprocess
import webbrowser

import psutil
from ddgs import DDGS

NOTES_FILE = "notes.json"


def open_website(site_name: str) -> str:
    """Opens saved websites in the default browser."""
    urls = {
        "whatsapp": "https://web.whatsapp.com",
        "leetcode": "https://leetcode.com/problemset/",
        "gemini": "https://gemini.google.com",
        "chatgpt": "https://chatgpt.com",
        "youtube": "https://www.youtube.com",
        "github": "https://github.com",
    }
    url = urls.get(site_name.lower().strip())
    if url:
        webbrowser.open(url)
        return f"Opening {site_name}."
    return f"Website '{site_name}' is not in the saved list."


def open_app(app_name: str) -> str:
    """Opens desktop apps on Windows."""
    name = app_name.lower().strip()
    if name in ("vscode", "vs code", "code"):
        subprocess.Popen("code", shell=True)
        return "Opening VS Code."
    elif name in ("intellij", "intellij idea"):
        candidates = (
            glob.glob(r"C:\Program Files\JetBrains\*\bin\idea64.exe")
            + glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Programs\*\bin\idea64.exe"))
            + glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Programs\JetBrains\*\bin\idea64.exe"))
        )
        if candidates:
            subprocess.Popen([candidates[0]])
            return "Opening IntelliJ IDEA."
        return "Could not find IntelliJ. Please check the installation path."
    elif name == "notepad":
        subprocess.Popen("notepad.exe")
        return "Opening Notepad."
    elif name == "calculator":
        subprocess.Popen("calc.exe")
        return "Opening Calculator."
    return f"App '{app_name}' is not configured."


def system_status() -> str:
    """Reports laptop battery percentage, CPU usage, and RAM usage."""
    cpu = psutil.cpu_percent(interval=0.3)
    ram = psutil.virtual_memory().percent
    battery = psutil.sensors_battery()
    if battery:
        status = "charging" if battery.power_plugged else "discharging"
        return f"Battery is at {int(battery.percent)} percent and {status}. CPU is at {cpu} percent, and RAM is at {ram} percent."
    return f"CPU is at {cpu} percent, and RAM is at {ram} percent."


def search_web(query: str) -> str:
    """Searches the web using DuckDuckGo and returns top snippets."""
    print(f"Searching web for: {query}")
    try:
        results = DDGS(timeout=8).text(query, max_results=3)
        if not results:
            return "No web results found."
        return "\n\n".join(f"Title: {r['title']}\nSnippet: {r['body']}" for r in results)
    except Exception as e:
        return f"Search failed: {e}"


def control_volume(action: str) -> str:
    """Controls Windows system volume: up, down, or mute."""
    key_map = {"mute": 173, "down": 174, "up": 175}
    vk = key_map.get(action.lower().strip())
    if not vk:
        return "Invalid volume action."
    repeats = 1 if action == "mute" else 5
    ps_cmd = (
        f"$w = New-Object -ComObject WScript.Shell; "
        f"1..{repeats} | ForEach-Object {{ $w.SendKeys([char]{vk}) }}"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], check=False)
    return "Toggling mute." if action == "mute" else f"Turning volume {action}."


def lock_screen() -> str:
    """Locks the Windows workstation."""
    subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
    return "Locking the screen."


def take_screenshot() -> str:
    """Takes a screenshot and saves it to the Pictures folder."""
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    save_path = os.path.join(
        os.path.expanduser("~"), "Pictures", f"jarvis_shot_{timestamp}.png"
    )
    ps_cmd = (
        "Add-Type -AssemblyName System.Windows.Forms,System.Drawing; "
        "$s = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; "
        "$bmp = New-Object System.Drawing.Bitmap($s.Width, $s.Height); "
        "$g = [System.Drawing.Graphics]::FromImage($bmp); "
        "$g.CopyFromScreen($s.Location, [System.Drawing.Point]::Empty, $s.Size); "
        f"$bmp.Save('{save_path}'); "
        "$g.Dispose(); $bmp.Dispose();"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], check=False)
    return "Screenshot saved to your Pictures folder."


def save_note(text: str) -> str:
    """Appends a voice note to local notes.json."""
    notes = []
    if os.path.exists(NOTES_FILE):
        try:
            with open(NOTES_FILE, "r", encoding="utf-8") as f:
                notes = json.load(f)
        except json.JSONDecodeError:
            notes = []
    notes.append(
        {"time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "note": text}
    )
    with open(NOTES_FILE, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=2)
    return f"Note saved: {text}"


def read_notes() -> str:
    """Reads the latest 3 saved notes."""
    if not os.path.exists(NOTES_FILE):
        return "You have no saved notes yet."
    try:
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            notes = json.load(f)
    except json.JSONDecodeError:
        return "Your notes file could not be read."
    if not notes:
        return "You have no saved notes yet."
    return "Your latest notes are: " + ". ".join(n["note"] for n in notes[-3:])


async def _fetch_whatsapp_notifications(max_items: int = 3):
    from winrt.windows.ui.notifications import NotificationKinds
    from winrt.windows.ui.notifications.management import (
        UserNotificationListener,
        UserNotificationListenerAccessStatus,
    )

    listener = UserNotificationListener.current
    access = await listener.request_access_async()
    if access != UserNotificationListenerAccessStatus.ALLOWED:
        return (
            None,
            "Notification access is denied. Enable it in Windows Settings under Privacy and Security, then Notifications.",
        )

    notifications = await listener.get_notifications_async(NotificationKinds.TOAST)
    messages = []
    for n in reversed(list(notifications)):
        try:
            app_name = n.app_info.display_info.display_name.lower()
            if "whatsapp" not in app_name:
                continue
            binding = n.notification.visual.get_binding("ToastGeneric")
            if not binding:
                continue
            texts = [
                t.text.strip()
                for t in binding.get_text_elements()
                if t.text and t.text.strip()
            ]
            if texts:
                sender = texts[0]
                body = " - ".join(texts[1:]) if len(texts) > 1 else ""
                messages.append(f"{sender}: {body}" if body else sender)
                if len(messages) >= max_items:
                    break
        except Exception:
            continue

    return messages, None


def read_whatsapp_notifications() -> str:
    """Reads the latest WhatsApp toast notifications from Windows."""
    try:
        messages, err = asyncio.run(_fetch_whatsapp_notifications(max_items=3))
        if err:
            return err
        if not messages:
            return "You have no unread WhatsApp notifications right now."
        return "Your latest WhatsApp notifications are: " + ". ".join(messages)
    except Exception as e:
        print(f"(Notification error: {e})")
        return "Could not read Windows notifications right now."


def get_clipboard_text() -> str:
    """Reads text currently copied to the Windows clipboard via PowerShell."""
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip()