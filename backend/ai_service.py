import os
import json
import urllib.request
import urllib.error

# For Python 3.8+ you might not need to load dotenv if the main app.py already loaded it,
# but it's safe to have if running standalone.

def generate_chat_response(student_data, user_message):
    """
    Takes the aggregated student data and the user's message,
    constructs a prompt, and calls the Gemini API via REST.
    """
    
    # Try to parse .env file first
    api_key = None
    try:
        # Resolve absolute path to .env just in case
        env_path = os.path.join(os.path.dirname(__file__), ".env")
        with open(env_path, "r") as f:
            for line in f:
                if line.startswith("GEMINI_API_KEY="):
                    api_key = line.strip().split("=", 1)[1]
                    # Remove any comments after the key
                    if " #" in api_key:
                        api_key = api_key.split(" #")[0].strip()
                    break
    except FileNotFoundError:
        pass
        
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        api_key = os.environ.get("GEMINI_API_KEY")
    
    # Check if API key is valid (not placeholder and not empty)
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        return "I am currently running in offline mode. Please add your Gemini API Key to the backend/.env file to activate my intelligence!"
        
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    
    # Constructing Context Injection Prompt
    prompt = f"""
    You are an AI assistant for a school monitoring dashboard called EduGuard.
    You are speaking to a parent about their child.
    
    Here is the student's current academic record from the database:
    {json.dumps(student_data, indent=2)}
    
    Be helpful, polite, and concise. Only answer based on the provided data.
    If the data does not contain the answer, politely say you don't have that information.
    
    Parent's Question: {user_message}
    """

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.4
        }
    }
    
    data = json.dumps(payload).encode('utf-8')
    
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            # Extract text from Gemini response structure
            try:
                ai_text = result['candidates'][0]['content']['parts'][0]['text']
                return ai_text
            except (KeyError, IndexError):
                return "I received an unexpected response format from the AI service."
    except urllib.error.HTTPError as e:
        print(f"Gemini API Error: {e.code} - {e.read().decode()}")
        return "I encountered an error while connecting to my intelligence core. Please check the API key or try again later."
    except Exception as e:
        print(f"Unexpected Error: {e}")
        return "An unexpected error occurred while processing your request."
