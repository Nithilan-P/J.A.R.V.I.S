import pyaudio
import numpy as np
import time
import struct
import math
import speech_recognition as sr

def get_rms(block):
    """Calculate RMS (volume level) of an audio block."""
    count = len(block) // 2
    format = "%dh" % (count)
    try:
        shorts = struct.unpack(format, block)
    except Exception:
        return 0
    sum_squares = 0.0
    for sample in shorts:
        n = sample * (1.0 / 32768.0)
        sum_squares += n * n
    return math.sqrt(sum_squares / count) if count > 0 else 0

def wait_for_double_clap(threshold=0.10, timeout=1.5):
    """
    Listens indefinitely until two claps (volume spikes) 
    are registered within 'timeout' seconds.
    """
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    # Adjusting rate to 44100 as it's standard for Windows microphones
    RATE = 44100

    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT,
                    channels=CHANNELS,
                    rate=RATE,
                    input=True,
                    frames_per_buffer=CHUNK)

    print("Background service active.")
    print("Waiting for double clap...")
    
    claps = 0
    last_clap_time = 0

    try:
        while True:
            data = stream.read(CHUNK, exception_on_overflow=False)
            rms = get_rms(data)
            
            if rms > threshold:
                now = time.time()
                # Ignore subsequent loud noise within 0.3 seconds to debounce a single long clap/noise
                if now - last_clap_time > 0.3:
                    if claps == 1 and (now - last_clap_time) > timeout:
                        # Too much time passed since first clap, start over
                        claps = 0
                        
                    claps += 1
                    last_clap_time = now
                    print(f"Clap {claps} detected! (Amplitude: {rms:.3f})")
                    
                    if claps >= 2:
                        print("Double clap confirmed!")
                        break
                        
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()

def wait_for_wake_phrase():
    """Listens specifically for 'wake up jarvis' after the claps."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Please say 'Wake up Jarvis'...")
        # Short timeout since it should be said right after the claps
        try:
            audio = r.listen(source, timeout=4, phrase_time_limit=4)
        except sr.WaitTimeoutError:
            print("Did not hear the wake phrase in time.")
            return False
            
        try:
            text = r.recognize_google(audio).lower()
            print(f"Heard: {text}")
            # Lenient matching
            if "jarvis" in text or "wake" in text:
                return True
        except sr.UnknownValueError:
            pass
        except sr.RequestError as e:
            print(f"STT error during wake phrase checking: {e}")
            
    return False
