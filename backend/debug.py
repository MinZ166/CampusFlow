import os

env_path = os.path.join(r"c:\Users\tarun\Documents\SM\backend", ".env")
api_key = None
try:
    with open(env_path, "r") as f:
        for line in f:
            if line.startswith("GEMINI_API_KEY="):
                api_key = line.strip().split("=", 1)[1]
                if " #" in api_key:
                    api_key = api_key.split(" #")[0].strip()
                break
except Exception as e:
    print(e)
print(f"Parsed key: '{api_key}'")
