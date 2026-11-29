import os
import re
import speech_recognition as sr
import webbrowser
import pyttsx3
import musicLibrary
import requests
from urllib.parse import quote_plus
from openai import OpenAI
from gtts import gTTS
import pygame

# pip install pocketsphinx

recognizer = sr.Recognizer()
engine = pyttsx3.init()
newsapi = os.getenv("NEWS_API_KEY", "1c61a5827c654d6585e6d5cb59383bf1")

def speak_old(text):
    engine.say(text)
    engine.runAndWait()

def speak(text):
    tts = gTTS(text)
    tts.save('temp.mp3') 

    # Initialize Pygame mixer
    pygame.mixer.init()

    # Load the MP3 file
    pygame.mixer.music.load('temp.mp3')

    # Play the MP3 file
    pygame.mixer.music.play()

    # Keep the program running until the music stops playing
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)
    
    pygame.mixer.music.unload()
    os.remove("temp.mp3") 

def aiProcess(command):
    client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url="https://api.groq.com/openai/v1")

    completion = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {"role": "system", "content": "You are a virtual assistant named Kortex. Reply in two or three short sentences of plain text, without markdown, tables or symbols."},
        {"role": "user", "content": command}
    ]
    )

    return completion.choices[0].message.content

def processCommand(c):
    if "open google" in c.lower():
        webbrowser.open("https://google.com")
    elif "open facebook" in c.lower():
        webbrowser.open("https://facebook.com")
    elif "open youtube" in c.lower():
        webbrowser.open("https://youtube.com")
    elif "open linkedin" in c.lower():
        webbrowser.open("https://linkedin.com")
    elif re.match(r"^(?:play|watch)(?:\s+|$)", c.strip(), re.IGNORECASE):
        query = re.sub(r"^(?:play|watch)\s*", "", c.strip(), flags=re.IGNORECASE)
        query = re.sub(r"\s+on\s+youtube\s*$", "", query, flags=re.IGNORECASE)
        query = re.sub(
            r"^(?:(?:the|a|an)\s+)?(?:song|music|movie|film|video|track)\s+",
            "",
            query,
            flags=re.IGNORECASE,
        ).strip()

        if not query:
            speak("What would you like me to play?")
        elif query.casefold() in musicLibrary.music:
            webbrowser.open(musicLibrary.music[query.casefold()])
        else:
            search_url = "https://www.youtube.com/results?search_query=" + quote_plus(query)
            webbrowser.open(search_url)

    elif "news" in c.lower():
        r = requests.get(f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsapi}")
        if r.status_code == 200:
            # Parse the JSON response
            data = r.json()
            
            # Extract the articles
            articles = data.get('articles', [])
            
            # Print the headlines
            for article in articles:
                speak(article['title'])

    else:
        # Let OpenAI handle the request
        output = aiProcess(c)
        speak(output) 


def isWakeWord(text):
    words = re.findall(r"\w+", text.casefold())
    return "kortex" in words or "cortex" in words



if __name__ == "__main__":
    speak("Hello Aditya, I am Kortex, your virtual assistant. How can I help you today?")
    r = sr.Recognizer()
    while True:
        print("recognizing...")
        try:
            with sr.Microphone() as source:
                print("Listening...")
                audio = r.listen(source, timeout=5, phrase_time_limit=3)
            word = r.recognize_google(audio)
            if isWakeWord(word):
                speak("yes Aditya?")
                with sr.Microphone() as source:
                    print("Kortex Active...")
                    audio = r.listen(source, timeout=5, phrase_time_limit=8)
                    command = r.recognize_google(audio)
                    processCommand(command)
        except sr.UnknownValueError:
            print("Speech not understood. Please repeat your command.")
        except sr.RequestError as e:
            print(f"Speech recognition service error: {e}")
        except Exception as e:
            print("Error; {0}".format(e))



