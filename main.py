import string

from audio import listen, speak
from commands import (
    control_volume,
    get_clipboard_text,
    lock_screen,
    open_app,
    open_website,
    read_notes,
    read_whatsapp_notifications,
    save_note,
    search_web,
    system_status,
    take_screenshot,
)
from llm import JarvisBrain

WAKE_WORD = "jarvis"
REQUIRE_WAKE_WORD = False


def main():
    brain = JarvisBrain(max_history=6)
    speak("Systems online. How may I assist you?")

    while True:
        user_input = listen()
        if not user_input:
            continue

        cmd = user_input.lower()
        cmd = cmd.translate(str.maketrans("", "", string.punctuation)).strip()
        if len(cmd) < 3:
            continue

        if REQUIRE_WAKE_WORD:
            if WAKE_WORD not in cmd:
                continue
            cmd = cmd.replace(WAKE_WORD, "").strip()
            if not cmd:
                speak("Yes, I'm listening.")
                continue

        if cmd in ("exit", "quit", "bye", "stop", "shut down", "shutdown"):
            speak("Shutting down. Have a productive day.")
            break

        # Instant local shortcuts
        if "whatsapp" in cmd and any(
            w in cmd
            for w in ("notification", "notifications", "message", "messages", "check", "read")
        ):
            speak(read_whatsapp_notifications())
            continue
        elif "whatsapp" in cmd:
            speak(open_website("whatsapp"))
            continue
        elif "leetcode" in cmd:
            speak(open_website("leetcode"))
            continue
        elif "gemini" in cmd:
            speak(open_website("gemini"))
            continue
        elif "chatgpt" in cmd or "chat gpt" in cmd:
            speak(open_website("chatgpt"))
            continue
        elif "youtube" in cmd:
            speak(open_website("youtube"))
            continue
        elif "github" in cmd:
            speak(open_website("github"))
            continue
        elif "vs code" in cmd or "vscode" in cmd:
            speak(open_app("vscode"))
            continue
        elif "intellij" in cmd:
            speak(open_app("intellij"))
            continue
        elif "notepad" in cmd:
            speak(open_app("notepad"))
            continue
        elif "calculator" in cmd:
            speak(open_app("calculator"))
            continue
        elif "battery" in cmd or "system status" in cmd or "cpu" in cmd or "ram" in cmd:
            speak(system_status())
            continue
        elif "volume up" in cmd or "increase volume" in cmd or "louder" in cmd:
            speak(control_volume("up"))
            continue
        elif "volume down" in cmd or "decrease volume" in cmd or "quieter" in cmd:
            speak(control_volume("down"))
            continue
        elif "mute" in cmd or "unmute" in cmd:
            speak(control_volume("mute"))
            continue
        elif "screenshot" in cmd or "screen shot" in cmd:
            speak(take_screenshot())
            continue
        elif "lock screen" in cmd or "lock laptop" in cmd or "lock my laptop" in cmd:
            speak(lock_screen())
            continue
        elif cmd.startswith(("note ", "take a note ", "remember ")):
            note_text = (
                cmd.replace("take a note ", "", 1)
                .replace("note ", "", 1)
                .replace("remember ", "", 1)
                .strip()
            )
            speak(save_note(note_text))
            continue
        elif "read notes" in cmd or "my notes" in cmd or "show notes" in cmd:
            speak(read_notes())
            continue
        elif cmd.startswith("search ") or "search for " in cmd:
            query = cmd.replace("search for ", "").replace("search ", "").strip()
            results = search_web(query)
            first_line = results.splitlines()[0] if results else "No results found."
            speak(f"Here is what I found. {first_line}")
            continue
        elif "clipboard" in cmd or "explain this" in cmd or "what did i copy" in cmd:
            clip = get_clipboard_text()
            if not clip:
                speak("Your clipboard is empty right now.")
                continue
            cmd = f"Briefly explain this in 1-2 simple sentences:\n\n{clip[:1500]}"

        # Fallback to Groq LLM with memory
        print("Thinking...")
        try:
            reply = brain.ask(cmd)
            speak(reply if reply else "I didn't get a clear response. Could you repeat that?")
        except Exception as e:
            print(f"(Groq LLM error: {e})")
            speak("Sorry, there was an error reaching the AI model.")


if __name__ == "__main__":
    main()