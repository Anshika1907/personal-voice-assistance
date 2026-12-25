import os
import time

from dotenv import load_dotenv
from groq import Groq

load_dotenv()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = (
    "You are JARVIS, a crisp, calm, highly intelligent AI assistant modeled after Tony Stark's system. "
    "Always reply in 1-2 short, direct sentences. Never read out raw URLs."
)


class JarvisBrain:
    def __init__(self, max_history: int = 6):
        self.chat_history = []
        self.max_history = max_history

    def ask(self, prompt: str) -> str:
        """Sends a prompt to Groq LLM with rolling conversation memory."""
        self.chat_history.append({"role": "user", "content": prompt})
        self.chat_history = self.chat_history[-self.max_history :]

        t0 = time.time()
        completion = groq_client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[{"role": "system", "content": SYSTEM_PROMPT}, *self.chat_history],
            temperature=0.5,
            max_tokens=150,
        )
        reply = completion.choices[0].message.content.strip()
        self.chat_history.append({"role": "assistant", "content": reply})
        print(f"[Groq LLM: {time.time() - t0:.2f}s]")
        return reply