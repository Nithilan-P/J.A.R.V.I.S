import speech_recognition as sr
import edge_tts
import pygame
import asyncio
import os
import tempfile
import time

# Initialize pygame mixer for audio playback
pygame.mixer.init()

def speak(text, voice="en-GB-RyanNeural"):
    """Convert text to speech and play it."""
    print(f"Jarvis: {text}")
    
    # Set up asyncio loop for edge-tts
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    # Create temp audio file
    temp_dir = tempfile.gettempdir()
    output_file = os.path.join(temp_dir, "jarvis_reply.mp3")
    
    communicate = edge_tts.Communicate(text, voice)
    loop.run_until_complete(communicate.save(output_file))
    
    # Play the file
    pygame.mixer.music.load(output_file)
    pygame.mixer.music.play()
    
    # Wait until playing is done
    while pygame.mixer.music.get_busy():
        time.sleep(0.1)
        
    pygame.mixer.music.unload()
    # It's good practice to try deleting the file, but Windows might lock it for a moment
    try:
        os.remove(output_file)
    except:
        pass

def listen_command(timeout=8, phrase_time_limit=15):
    """Listen to the user's command."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening for command...")
        # Quickly adapt to noise
        r.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            print("Listening timed out.")
            return None
            
    try:
        print("Recognizing command...")
        text = r.recognize_google(audio)
        print(f"You said: {text}")
        return text
    except sr.UnknownValueError:
        print("Could not understand the audio.")
        return None
    except sr.RequestError as e:
        print(f"STT error: {e}")
        return None
