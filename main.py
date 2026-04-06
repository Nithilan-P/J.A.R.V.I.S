import os
import sys
from dotenv import load_dotenv
from wake_word import wait_for_double_clap, wait_for_wake_phrase
from audio_engine import speak, listen_command
from brain import generate_response, parse_action
from skills import open_software

def main():
    # Load environment variables
    load_dotenv()
    
    print("=========================================")
    print("       JARVIS SYSTEM OFFLINE             ")
    print("=========================================")
    
    if not os.getenv("GEMINI_API_KEY"):
        print("WARNING: GEMINI_API_KEY is not set in your .env file.")
        print("Jarvis will not be able to generate intelligent responses.")
        print("=========================================")

    print("Initializing Jarvis System...")
    
    # You can uncomment this if you want Jarvis to announce when it boots up initially
    # speak("Systems initialized. I am online and ready, sir.", voice="en-GB-RyanNeural")

    while True:
        try:
            # 1. Wait for double clap (standby mode)
            wait_for_double_clap(threshold=0.10, timeout=1.5)
            
            # 2. Wait for phrase 'wake up jarvis' immediately after clap
            if wait_for_wake_phrase():
                # Jarvis is fully awake
                speak("How can I help you today sir?", voice="en-GB-RyanNeural")
                
                # 3. Enter active conversation loop
                while True:
                    # Listen for the user's specific command
                    command = listen_command(timeout=8, phrase_time_limit=15)
                    
                    if command:
                        # If user dismisses jarvis
                        if "goodbye" in command.lower() or "go to sleep" in command.lower() or "that's all" in command.lower():
                            speak("Very well sir. Standing by.", voice="en-GB-RyanNeural")
                            break
                            
                        # 4. Neural Processing
                        raw_response = generate_response(command)
                        
                        # 5. Parse any actions to take (like opening software)
                        clean_text, app_to_open = parse_action(raw_response)
                        
                        # Speak the response out loud
                        speak(clean_text, voice="en-GB-RyanNeural")
                        
                        # Execute actions
                        if app_to_open:
                            open_software(app_to_open)
                            # After opening an app, usually we might assume the interaction is over 
                            # and go back to sleep. You can remove the break if you want him to stay awake.
                            break
                            
                    else:
                        # Didn't hear anything clearly, go back to sleep
                        print("No command heard. Going back to standby.")
                        break
                        
            # Go back to the very beginning (waiting for claps)
            print("Returning to standby mode.")
        
        except KeyboardInterrupt:
            print("\nShutting down Jarvis...")
            sys.exit(0)
        except Exception as e:
            print(f"Unexpected error in main loop: {e}")

if __name__ == "__main__":
    main()
