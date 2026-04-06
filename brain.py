import os
import google.generativeai as genai
from dotenv import load_dotenv
import re

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if API_KEY:
    genai.configure(api_key=API_KEY)
    
system_instruction = """You are JARVIS, a highly advanced, ultra-efficient, and courteous AI assistant created to serve your user. 
Always be extremely polite, address the user as 'Sir' or 'Boss', and keep your answers concise and conversational, just like in the Iron Man movies.
If the user asks you to open a software, website, or app, output exactly this format somewhere in your text: [OPEN: app name]
For example: 'Right away sir, opening Notepad.' [OPEN: notepad]
Do not use asterisks or markdown in your speech, as it will be read aloud by a text to speech engine. Keep it pure spoken text.
Remember to sound sophisticated and understanding. 
"""

def generate_response(prompt):
    """Send user prompt to Gemini and return the text."""
    if not API_KEY:
        return "Sir, my Gemini API key is missing. Please configure it in the env file."
        
    try:
        model = genai.GenerativeModel(
            model_name="gemini-flash-latest",
            system_instruction=system_instruction
        )
        
        # Initialize the global chat session if it doesn't exist
        if not hasattr(generate_response, "chat"):
            generate_response.chat = model.start_chat(history=[])
            
        print("Jarvis is thinking...")
        response = generate_response.chat.send_message(prompt)
        return response.text
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return "I'm sorry sir, I seem to be having trouble accessing my neural network right now."
        
def parse_action(response_text):
    """Parse out actions like [OPEN: app_name] from the text."""
    match = re.search(r"\[OPEN:\s*(.+?)\]", response_text, re.IGNORECASE)
    app_name = None
    clean_text = response_text
    
    if match:
        app_name = match.group(1).strip()
        # Remove the action tag from the text so it's not spoken aloud
        clean_text = re.sub(r"\[OPEN:\s*.+?\]", "", response_text, flags=re.IGNORECASE).strip()
        
    return clean_text, app_name
