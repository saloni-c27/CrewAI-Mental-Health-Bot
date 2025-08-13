# src/mental_health_support_bot/main.py
import json
import os
from dotenv import load_dotenv
from mental_health_support_bot.crew import MentalHealthSupportCrew

def run(user_text: str):
    load_dotenv()
    app = MentalHealthSupportCrew().crew()
    # The first task expects the user's text as input
    result = app.kickoff(inputs={"input": user_text})
    return result

if __name__ == "__main__":
    print("Mental Health Support Bot")
    print("Type your message (Ctrl+C to exit):\n")
    try:
        while True:
            user_text = input("> ")
            if not user_text.strip():
                continue
            output = run(user_text)
            # Crew result may be a string or object. Just print it.
            print("\n--- BOT OUTPUT ---")
            print(output)
            print("------------------\n")
    except KeyboardInterrupt:
        print("\nBye! Take care.")

