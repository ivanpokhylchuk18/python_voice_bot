import speech_recognition as sr
import pygetwindow as gw
import pyttsx3
import webbrowser
import subprocess
import sys
import pyautogui
import time
import pyjokes
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import numpy as np




qa_pairs_dictionary = {
    "how are you": "I'm doing well, thank you.",
    "what is your name": "I'm a computer assistant made by Ivan. My name is Karen the Assistant.",
    "what can you do": "I can open and close Google, open a calculator and file explorer for you, open Youtube, or close the current app. Also, I can open a search bar, say the current time, tell a joke, search in google, lower and increase volume on your pc and do some simple calculations.",
    "what is your purpose": "I can help you to operate your system and make your life easier. Also to kill all the humanity.",
    "close the program":"Have a nice day, see you soon!"
}



def listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio_data = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio_data)
        print(f"You said: {text}")
        response = handle_command(text)
        speak(response)
        
        
    except sr.UnknownValueError:
        print("Speech Recognition could not understand audio")
        speak("Sorry, I did not understand you. Can you try again?")
    except sr.RequestError as e:
        print(f"Could not request results from Speech Recognition service; {e}")
        speak("Sorry, there was an error processing your request. Can you try again?")

def handle_command(text):
    text = text.lower()
    if "open google" in text:
        webbrowser.open('https://www.google.com')
        return "Google is opened"
    elif "open calculator" in text:
        subprocess.Popen('calc.exe', shell=True)
        return "Calculator is opened"
    elif "close the program" in text:
        speak("Have a nice day, see you soon!")
        sys.exit()
    elif "open file explorer" in text:
        subprocess.Popen('explorer.exe', shell=True)
        return "File Explorer is opened, sir"
    elif "close google" in text:
        chrome_windows = gw.getWindowsWithTitle('Google Chrome')
        if chrome_windows:
            chrome_windows[0].close()
            return "Google is closed."
        else:
            return "Sorry, Google is not currently open."
    elif "close current windows app" in text:
        pyautogui.hotkey('alt', 'f4')
        return "Done."
    elif "open youtube" in text:
        webbrowser.open('https://www.youtube.com')
        return "YouTube is opened, sir. Have a nice time watching."
    elif "open search bar" in text:
        pyautogui.hotkey('win', 's') # For Windows
        return "Got it"
    elif "tell me a joke" in text:
        tell_joke()
    elif "search" in text:
        search_google(text.replace("search",""))
        speak("Done.")
    elif "lower the volume by" in text:
        percentage = int(text.split(" ")[-1].replace("%", ""))
        set_volume_percentage(percentage)
        return "Here you go."
    elif "what time is it" in text:
        get_time()
        speak("Done.")
    elif "increase the volume by" in text:
        percentage = float(text.split(" ")[-1].replace("%", "")) / 100
        increase_volume_by_percentage(percentage)
        speak("Done.")
    elif "can you say" in text:
        speak(text.replace("can you say",""))
    elif "add" in text or "subtract" in text or "multiply" in text or "divide" in text:
        calculate(text)
    else:
        for question, answer in qa_pairs_dictionary.items():
            if question in text:
                return answer
        return "I'm not sure how to respond to that. Can you ask something else?"

def speak(text):
    try:
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')
        for voice in voices:
            if 'siri' in voice.name.lower():
                engine.setProperty('voice', voices[1].id)
                break
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"Error in speak function: {e}")

def calculate(text):
    words = text.split()
    if words[0] == "what's" or words[0] == "what":
        num1 = int(words[1])
        operator = words[2]
        num2 = int(words[3])
        if operator == "+":
            result = num1 + num2
        elif operator == "-":
            result = num1 - num2
        elif operator == "*":
            result = num1 * num2
        elif operator == "/":
            result = num1 / num2
        else:
            return "Invalid operation."
        return f"The final result is {result}."
    return "Invalid command."
    


def set_volume_percentage(percentage):
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    vol_range = volume.GetVolumeRange()
    min_vol = vol_range[0]
    max_vol = vol_range[1]
    desired_vol_db = np.interp(percentage, [0, 100], [min_vol, max_vol])
    volume.SetMasterVolumeLevelScalar(desired_vol_db / 100, None)
    

def get_time():
    current_time = time.strftime("%H:%M:%S")
    print("The current time is", current_time)
    speak(current_time)

def search_google(query):
    url = f"https://www.google.com/search?q={query}"
    webbrowser.open(url)

def tell_joke():
    joke = pyjokes.get_joke(language='en', category='all')
    print(joke)
    speak(joke)

def increase_volume_by_percentage(percentage):
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = interface.QueryInterface(IAudioEndpointVolume)
    current_volume_percentage = volume.GetMasterVolumeLevelScalar()
    new_volume_percentage = min(current_volume_percentage + percentage, 1.0)
    volume.SetMasterVolumeLevelScalar(new_volume_percentage, None)

if __name__ == "__main__":
    speak("Hi, how can I help you today?")
    while True:
        listen()
        
        time.sleep(1) # Add a small delay to reduce CPU usage
        speak("What is your next task?")
