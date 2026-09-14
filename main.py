import os
import speech_recognition as sr
import webbrowser
import pyttsx3
import musicLibrary
import requests
import re
from openai import OpenAI
from gtts import gTTS
import pygame
from urllib.parse import quote

# pip install pocketsphinx

recognizer = sr.Recognizer()
engine = pyttsx3.init()
newsapi = os.getenv("NEWS_API_KEY", "")
MICROPHONE_INDEX = int(os.getenv("MICROPHONE_INDEX", "1"))
SEARCH_URLS = {
    "youtube": "https://www.youtube.com/results?search_query={query}",
    "google": "https://www.google.com/search?q={query}",
    "bing": "https://www.bing.com/search?q={query}",
    "amazon": "https://www.amazon.com/s?k={query}",
    "spotify": "https://open.spotify.com/search/{query}",
    "wikipedia": "https://en.wikipedia.org/w/index.php?search={query}",
    "facebook": "https://www.facebook.com/search/top?q={query}",
    "linkedin": "https://www.linkedin.com/search/results/all/?keywords={query}",
    "maps": "https://www.google.com/maps/search/{query}",
}


def has_valid_value(value):
    return bool(value) and not value.startswith("YOUR_")

def speak_old(text):
    engine.say(text)
    engine.runAndWait()

def speak(text):
    try:
        tts = gTTS(text)
        tts.save('temp.mp3')
        if not os.path.exists('temp.mp3'):
            raise RuntimeError("Google TTS did not create temp.mp3")

        pygame.mixer.init()
        pygame.mixer.music.load('temp.mp3')
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
    except Exception as error:
        print(f"TTS error; {error}")
        speak_old(text)
    finally:
        if os.path.exists('temp.mp3'):
            try:
                if pygame.mixer.get_init():
                    pygame.mixer.music.stop()
                    pygame.mixer.music.unload()
            except pygame.error:
                pass
            try:
                os.remove('temp.mp3')
            except PermissionError:
                print("TTS cleanup skipped because temp.mp3 is still in use")

def aiProcess(command):
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not has_valid_value(api_key):
        return "OpenAI API key is not configured. Please set the OPENAI_API_KEY environment variable."

    client = OpenAI(api_key=api_key)

    completion = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a virtual assistant named jarvis skilled in general tasks like Alexa and Google Cloud. Give short responses please"},
            {"role": "user", "content": command}
        ]
    )

    return completion.choices[0].message.content

def search_url(command):
    """Return a search URL for commands such as 'search jazz on YouTube'."""
    normalized = command.strip()
    match = re.match(
        r"^(?:search|find)\s+(?P<query>.+?)\s+(?:on|in)\s+(?P<app>[\w ]+)$",
        normalized,
        re.IGNORECASE,
    )
    if not match:
        match = re.match(
            r"^(?:search|find)\s+(?P<app>youtube|google|bing|amazon|spotify|wikipedia|facebook|linkedin|maps)\s+for\s+(?P<query>.+)$",
            normalized,
            re.IGNORECASE,
        )
    if not match:
        match = re.match(
            r"^(?P<app>youtube|google|bing|amazon|spotify|wikipedia|facebook|linkedin|maps)\s+search\s+(?P<query>.+)$",
            normalized,
            re.IGNORECASE,
        )
    if not match:
        return None

    query = match.group("query").strip()
    app = match.group("app").strip().lower()
    if not query:
        return None

    encoded_query = quote(query)
    template = SEARCH_URLS.get(app)
    if template:
        return template.format(query=encoded_query)

    # For an app without a dedicated URL, use web search to find that app's result.
    return f"https://www.google.com/search?q={quote(f'{query} {app}')}"

def processCommand(c):
    command = c.lower()
    search_target = search_url(c)
    if search_target:
        webbrowser.open_new_tab(search_target)
    elif "open google" in command:
        webbrowser.open("https://google.com")
    elif "open facebook" in command:
        webbrowser.open("https://facebook.com")
    elif "open youtube" in command:
        webbrowser.open("https://youtube.com")
    elif "open linkedin" in command:
        webbrowser.open("https://linkedin.com")
    elif command.startswith("play"):
        song = command.split(" ")[1]
        link = musicLibrary.music[song]
        webbrowser.open(link)

    elif "news" in command:
        if not has_valid_value(newsapi):
            speak("News API key is not configured. Please set the NEWS_API_KEY environment variable.")
            return

        r = requests.get(f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsapi}")
        if r.status_code == 200:
            data = r.json()
            articles = data.get('articles', [])
            for article in articles:
                speak(article['title'])
        else:
            speak("Unable to fetch the latest news right now.")

    else:
        output = aiProcess(c)
        speak(output)

def is_direct_command(command):
    command = command.lower().strip()
    return (
        command.startswith(("open ", "play "))
        or command == "news"
        or command.startswith(("search ", "find "))
        or "youtube search" in command
    )


if __name__ == "__main__":
    speak("Initializing Jarvis....")
    r = sr.Recognizer()
    r.pause_threshold = 1.0
    r.energy_threshold = 400

    try:
        microphone = sr.Microphone(device_index=MICROPHONE_INDEX)
    except AttributeError as error:
        print(f"Microphone setup failed: {error}")
        raise SystemExit(1)

    while True:
        print("recognizing...")
        try:
            with microphone as source:
                r.adjust_for_ambient_noise(source, duration=0.5)
                print("Listening...")
                audio = r.listen(source, timeout=5, phrase_time_limit=3)

            word = r.recognize_google(audio, language="en-in")
            print(f"Heard: {word}")
            if "jarvis" in word.lower():
                speak("Ya")
                command = word[word.lower().find("jarvis") + len("jarvis"):].strip()
                if not command:
                    with microphone as source:
                        print("Jarvis Active...")
                        r.adjust_for_ambient_noise(source, duration=0.5)
                        audio = r.listen(source, timeout=5, phrase_time_limit=20)
                        command = r.recognize_google(audio, language="en-in")
                print(f"Command: {command}")
                processCommand(command)
            elif is_direct_command(word):
                print(f"Direct command: {word}")
                processCommand(word)

        except sr.WaitTimeoutError:
            print("No speech detected. Please try again.")
        except sr.UnknownValueError:
            print("Speech was not clear. Please try again.")
        except sr.RequestError as e:
            print(f"Speech recognition request failed: {e}")
        except Exception as e:
            print(f"Audio/runtime error ({type(e).__name__}): {e!r}")



