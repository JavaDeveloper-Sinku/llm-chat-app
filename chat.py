import os
from dotenv import load_dotenv
from openai import (
    OpenAI,
    APIConnectionError,
    AuthenticationError,
    RateLimitError,
    APIStatusError,
)
from config import BASE_URL, MODEL, MAX_TOKENS, SYSTEM_PROMPT

load_dotenv()

api_key = os.getenv("FREEAI_API_KEY")
if not api_key:
    print("Error: .env file mein FREEAI_API_KEY nahi mili.")
    raise SystemExit(1)

client = OpenAI(base_url=BASE_URL, api_key=api_key)

history = [{"role": "system", "content": SYSTEM_PROMPT}]

print("Chat shuru! 'exit' likho band karne ke liye.\n")

while True:
    try:
        user_input = input("You: ")
    except (KeyboardInterrupt, EOFError):
        print("\nBye!")
        break

    if user_input.lower() in ["exit", "quit"]:
        print("Bye!")
        break
    if not user_input.strip():
        continue  # khaali message ignore karo

    history.append({"role": "user", "content": user_input})

    try:
        stream = client.chat.completions.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            messages=history,
            stream=True,
        )

        print("AI: ", end="", flush=True)
        reply = ""
        for chunk in stream:
            if not chunk.choices:
                continue
            piece = chunk.choices[0].delta.content
            if piece:
                print(piece, end="", flush=True)
                reply += piece
        print("\n")
        history.append({"role": "assistant", "content": reply})

    except AuthenticationError:
        print("\nAPI key galat hai. .env check karo.\n")
        history.pop()
    except RateLimitError:
        print("\nBahut zyada requests ho gayi. Thoda ruk ke try karo.\n")
        history.pop()
    except APIConnectionError:
        print("\nInternet ya server se connect nahi ho paya.\n")
        history.pop()
    except APIStatusError as e:
        print(f"\nServer error ({e.status_code}). Thodi der baad try karo.\n")
        history.pop()


        