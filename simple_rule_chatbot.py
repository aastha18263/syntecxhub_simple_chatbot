"""
Simple Rule-Based Chatbot
File: simple_rule_chatbot.py

Description:
- Implements a console-based rule-driven chatbot using pattern matching (regex).
- Supports intents: greeting, goodbye, help, small-talk, ask (knowledge-base), fallback.
- Small knowledge base included (can be expanded in kb.json).
- Logs conversation to 'conversation_log.txt'.

How to run:
1. Make sure you have Python 3.7+ installed.
2. Save this file and run:
   python simple_rule_chatbot.py

Example usage:
> hi
Bot: Hello! I am SyntexBot. How can I help you today?
> what is your name
Bot: I'm SyntexBot, a simple rule-based chatbot.
> tell me about python
Bot: Python is a high-level, interpreted programming language. (from KB)
> bye
Bot: Goodbye! Have a nice day.

You can extend the KNOWLEDGE_BASE or PATTERN_RESPONSES to add domain-specific answers.
"""

import re
import json
from datetime import datetime
from pathlib import Path

# ---------- Configuration ----------
CONVERSATION_LOG = Path("conversation_log.txt")
KB_FILE = Path("kb.json")

# A small built-in knowledge base (fallback to file if present)
DEFAULT_KB = {
    "python": "Python is a high-level, interpreted programming language.",
    "machine learning": "Machine learning enables systems to learn from data and make predictions.",
    "chatbot": "A chatbot is a software application used to conduct an on-line chat conversation via text or text-to-speech.",
    "syntexhub": "Syntexhub is an example platform (project prompt) — this chatbot is a demo for that internship project."
}

# Pattern-based responses for simple intents
PATTERN_RESPONSES = [
    # greetings
    (r"\b(hi|hello|hey|hola|namaste)\b", "Hello! I am SyntexBot. How can I help you today?"),
    # goodbye
    (r"\b(bye|goodbye|see ya|see you|later)\b", "Goodbye! Have a nice day."),
    # thanks
    (r"\b(thanks|thank you|thx)\b", "You're welcome!"),
    # asking bot name
    (r"\b(what\s+is\s+your\s+name|your\s+name)\b", "I'm SyntexBot, a simple rule-based chatbot."),
    # help intent
    (r"\b(help|what\s+can\s+you\s+do|how\s+can\s+you\s+help)\b",
     "I can answer simple questions, provide domain facts from a small knowledge base, and log conversations. Try asking about Python or machine learning."),
    # small talk
    (r"\b(how\s+are\s+you|how are you doing)\b", "I'm just a program, but I'm running fine — thanks for asking!"),
    (r"\b(what\s+are\s+you\s+doing)\b", "Talking to you! Feel free to ask me anything from the knowledge base."),
]

FALLBACK_RESPONSES = [
    "Sorry, I didn't understand that. Could you rephrase?",
    "Hmm, I don't know the answer to that yet. Try asking something else or check the knowledge base.",
]

# ---------- Utility functions ----------

def load_knowledge_base(path: Path):
    """Load knowledge base from JSON file, else use DEFAULT_KB."""
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception as e:
            print(f"Failed to load KB from {path}: {e}")
    return DEFAULT_KB


def save_conversation_log(user_msg: str, bot_msg: str):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{now}] USER: {user_msg}\n[{now}] BOT: {bot_msg}\n\n"
    try:
        with CONVERSATION_LOG.open("a", encoding="utf-8") as f:
            f.write(entry)
    except Exception as e:
        print(f"Warning: could not write conversation log: {e}")


def match_patterns(message: str):
    """Check pattern list and return the first matching response."""
    msg = message.lower()
    for pattern, response in PATTERN_RESPONSES:
        if re.search(pattern, msg):
            return response
    return None


def query_kb(message: str, kb: dict):
    """Try to find a KB entry best matching the message.
    Strategy: look for known keywords (exact or substring) in the message.
    Returns the KB answer or None.
    """
    msg = message.lower()
    # 1. direct keyword match
    for key in kb:
        if key.lower() == msg.strip():
            return kb[key]
    # 2. substring match
    for key in kb:
        if key.lower() in msg:
            return kb[key]
    # 3. word match (any word equals a key)
    words = re.findall(r"\w+", msg)
    for w in words:
        if w in (k.lower() for k in kb):
            return kb.get(w)
    return None


# ---------- Main chatbot logic ----------

def respond(message: str, kb: dict):
    message = message.strip()
    if not message:
        return "Please say something so I can help."

    # 1. pattern responses
    pat = match_patterns(message)
    if pat:
        return pat

    # 2. check if user is asking a question (ends with '?') and query KB
    kb_ans = query_kb(message, kb)
    if kb_ans:
        return f"{kb_ans}"

    # 3. fallback
    return FALLBACK_RESPONSES[0]


def interactive_loop():
    print("Welcome to SyntexBot — a simple rule-based chatbot.")
    print("Type 'exit' or 'quit' or press Ctrl+C to end the conversation.")
    kb = load_knowledge_base(KB_FILE)

    try:
        while True:
            user_input = input("You: ").strip()
            if not user_input:
                print("Bot: Please type a message.")
                continue

            if user_input.lower() in {"exit", "quit", "q"}:
                farewell = "Goodbye! Conversation ended."
                print(f"Bot: {farewell}")
                save_conversation_log(user_input, farewell)
                break

            bot_reply = respond(user_input, kb)
            print(f"Bot: {bot_reply}")
            save_conversation_log(user_input, bot_reply)
    except KeyboardInterrupt:
        print("\nBot: Bye — conversation saved (if possible).")
    except Exception as e:
        print(f"An error occurred: {e}")


# ---------- Optional: create default kb file if it doesn't exist ----------

def ensure_default_kb_file():
    if not KB_FILE.exists():
        try:
            with KB_FILE.open("w", encoding="utf-8") as f:
                json.dump(DEFAULT_KB, f, indent=2)
            print(f"Created default knowledge base at {KB_FILE}")
        except Exception as e:
            print(f"Could not create KB file: {e}")


# ---------- Run as script ----------
if __name__ == "__main__":
    ensure_default_kb_file()
    interactive_loop()