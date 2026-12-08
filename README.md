# Kortex -- Voice-Controlled Virtual Assistant

Kortex is a Python-based voice-controlled virtual assistant. It listens
for a wake word, accepts spoken commands, and performs actions such as
opening websites, playing music or videos on YouTube, reading top Indian
news headlines aloud, and answering general questions using an AI model
through the Groq API.

This README explains the project from the beginning, including its
workflow, files, features, setup, and how to run it.

## 1. Project overview

The assistant follows a simple voice interaction cycle:

1.  Kortex greets the user when the program starts.
2.  It continuously listens through the computer's microphone.
3.  It checks whether the user said the wake word **"Kortex"** or
    **"Cortex"**.
4.  After detecting the wake word, it asks for a command and listens
    again.
5.  It checks the command and selects the matching action:
    -   Open a supported website.
    -   Play a saved song or search YouTube for a requested item.
    -   Fetch and speak top headlines for India.
    -   Send any other command to the AI model and speak its response.
6.  It returns to listening for the wake word.

## 2. Features

  -----------------------------------------------------------------------
  Feature                             What it does
  ----------------------------------- -----------------------------------
  Wake-word detection                 Activates command listening when it
                                      hears "Kortex" or "Cortex".

  Website opening                     Opens Google, Facebook, YouTube, or
                                      LinkedIn in the default browser.

  Music and video                     Opens a saved YouTube link or
                                      searches YouTube for the requested
                                      song/video.

  News headlines                      Fetches top headlines for India
                                      using NewsAPI and reads the titles
                                      aloud.

  AI responses                        Sends general questions to a
                                      Groq-hosted chat model and speaks
                                      the response.

  Text-to-speech                      Converts text into audio so the
                                      assistant can respond verbally.
  -----------------------------------------------------------------------

## 3. Project files

Keep these files in the same project folder:

``` text
Kortex/
├── main.py
├── musicLibrary.py
└── client.py
```

### `main.py` -- Main application

This is the main program. It:

-   Imports the libraries needed for speech recognition, browser
    control, text-to-speech, HTTP requests, and AI responses.
-   Creates the speech recognizer and text-to-speech engine.
-   Defines the `speak()` function to convert text into speech using
    gTTS and play the generated MP3 with Pygame.
-   Defines `aiProcess()` to send a user's command to the Groq API.
-   Defines `processCommand()` to decide what action to perform.
-   Defines `isWakeWord()` to detect "Kortex" or "Cortex".
-   Starts the continuous microphone-listening loop when the file is run
    directly.

### `musicLibrary.py` -- Saved music collection

This file contains a Python dictionary named `music`. Each dictionary
entry maps a song name to its YouTube URL. When a user asks to play a
name that exists in this dictionary, Kortex opens its saved link
directly. The current dictionary includes "pal pal dil ke pass",
"march", "skyfall", and "wolf".

To add another saved song, add another entry:

``` python
music = {
    "song name": "https://www.youtube.com/watch?v=VIDEO_ID"
}
```

If a requested title is not in the dictionary, Kortex searches YouTube
for it instead.

### `client.py` -- Standalone AI API test

This file is a small, separate example that creates a Groq-compatible
client using the OpenAI Python SDK, sends the sample prompt "what is
coding" to the configured model, and prints the returned text.

It is useful for testing the API connection independently. The main
assistant already has its own AI request function in `main.py`;
`client.py` is not imported by the main program.

## 4. Technologies and libraries

  -----------------------------------------------------------------------
  Technology / library                Purpose in this project
  ----------------------------------- -----------------------------------
  Python                              Main programming language.

  `SpeechRecognition`                 Captures microphone audio and
                                      converts speech to text using
                                      Google's recognition service.

  `PyAudio`                           Common microphone/audio input
                                      dependency used by
                                      SpeechRecognition.

  `pyttsx3`                           Initializes a local text-to-speech
                                      engine; `speak_old()` uses it.

  `gTTS`                              Converts response text into an MP3
                                      audio file.

  `pygame`                            Plays the generated MP3 audio.

  `requests`                          Sends an HTTP request to NewsAPI.

  `openai`                            Provides the client interface used
                                      to call the Groq API.

  `musicLibrary`                      Supplies the saved
                                      song-to-YouTube-link dictionary.

  `webbrowser`                        Opens websites and YouTube
                                      links/search results in the default
                                      browser.

  `re`                                Matches commands and cleans up
                                      play/watch requests.

  `urllib.parse.quote_plus`           Encodes search text so it can be
                                      safely placed in a YouTube search
                                      URL.

  `os`                                Reads environment variables and
                                      removes the temporary MP3 file.
  -----------------------------------------------------------------------

## 5. How the main program works

### Step 1: Import modules and initialize services

`main.py` imports the required Python modules. It creates a
`SpeechRecognition` recognizer and initializes `pyttsx3`. It also reads
the NewsAPI key from the `NEWS_API_KEY` environment variable (the
current source contains a fallback value; see the security note below).

### Step 2: Speak to the user

The `speak(text)` function:

1.  Receives a text string.
2.  Uses `gTTS` to convert the text into speech.
3.  Saves the audio temporarily as `temp.mp3`.
4.  Initializes the Pygame mixer and loads the MP3.
5.  Plays the audio and waits until playback finishes.
6.  Unloads the audio and deletes the temporary file.

There is also a `speak_old(text)` function that uses `pyttsx3` for local
text-to-speech, but the main flow calls `speak()`.

### Step 3: Detect the wake word

The `isWakeWord(text)` function converts the recognized text to
lowercase form, extracts words, and checks whether one of them is
`kortex` or `cortex`. This prevents a partial match inside a longer word
from activating the assistant.

### Step 4: Listen for a command

Inside the `if __name__ == "__main__":` block, Kortex gives its greeting
and enters an infinite loop. It listens through the microphone for up to
5 seconds, with a phrase limit of 3 seconds. It sends the recorded audio
to Google's speech-recognition service to obtain text.

If the wake word is detected, Kortex says "yes Aditya?" and listens for
the actual command for up to 5 seconds, with a phrase limit of 8
seconds. The recognized command is passed to `processCommand()`.

### Step 5: Process the command

The `processCommand(c)` function checks the command in this order:

-   **Website commands:** phrases containing "open google", "open
    facebook", "open youtube", or "open linkedin" open the corresponding
    website.
-   **Play/watch commands:** commands beginning with "play" or "watch"
    are cleaned to remove the command word, an optional trailing "on
    YouTube", and introductory media words such as "song", "music",
    "movie", "film", "video", or "track".
    -   If the cleaned title is empty, Kortex asks what the user wants
        to play.
    -   If the title exists in `musicLibrary.music`, it opens the saved
        YouTube URL.
    -   Otherwise, it creates a YouTube search URL and opens the search
        results.
-   **News command:** if the command contains "news", the program
    requests top Indian headlines from NewsAPI. When the HTTP response
    status is 200, it reads each article title aloud.
-   **Other commands:** anything not matched by the above conditions is
    sent to `aiProcess()` and the returned answer is spoken.

### Step 6: Generate an AI response

`aiProcess(command)` creates an OpenAI-SDK client configured with the
Groq API base URL and the `GROQ_API_KEY` environment variable. It sends
the user's command to the `openai/gpt-oss-20b` model. The system
instruction tells the model to act as Kortex and respond in two or three
short sentences of plain text. The function returns the model's response
text.

## 6. Installation and setup

### Requirements

-   Python 3.9 or later is recommended.
-   A working microphone and speakers/headphones.
-   Internet access (speech recognition, gTTS, NewsAPI, Groq, and
    YouTube features use online services).
-   A Groq API key.
-   A NewsAPI key for the news feature.

### Create and activate a virtual environment (recommended)

**Windows PowerShell:**

``` powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

``` bash
pip install SpeechRecognition PyAudio pyttsx3 requests openai gTTS pygame
```

Microphone support can require operating-system audio dependencies. If
installing `PyAudio` fails, install the appropriate audio development
package or wheel for your operating system, then retry.

The source file includes a comment mentioning PocketSphinx, but the
current recognition flow calls `recognize_google()`. PocketSphinx is
therefore not required by the code as currently written.

## 7. Configure API keys securely

Set these environment variables before running the project:

-   `GROQ_API_KEY` -- required for AI answers.
-   `NEWS_API_KEY` -- required for the news feature.

**Windows PowerShell (current terminal session):**

``` powershell
$env:GROQ_API_KEY="your_groq_api_key"
$env:NEWS_API_KEY="your_newsapi_key"
```

**macOS / Linux (current terminal session):**

``` bash
export GROQ_API_KEY="your_groq_api_key"
export NEWS_API_KEY="your_newsapi_key"
```

Do not paste real API keys into source code, README files, screenshots,
or public GitHub repositories. The uploaded `main.py` contains a
hard-coded fallback value for `NEWS_API_KEY`. Remove that fallback and
use only the environment variable. If the key in the source has ever
been a real active key or has been shared publicly, revoke/rotate it
with the provider. The separate `client.py` comment mentions
`OPENAI_API_KEY`, but its actual code reads `GROQ_API_KEY`.

## 8. Run the project

From the project folder, with the virtual environment activated and
environment variables configured:

``` bash
python main.py
```

Say **"Kortex"** or **"Cortex"** when the program is listening. After it
responds, speak a command such as:

-   "Open Google"
-   "Open YouTube"
-   "Play Skyfall"
-   "Play a song called \[song title\]"
-   "Watch \[video topic\] on YouTube"
-   "Tell me today's news"
-   "What is machine learning?"

To test the API separately:

``` bash
python client.py
```

## 9. Example interaction

``` text
Kortex: Hello Aditya, I am Kortex, your virtual assistant. How can I help you today?

User: Kortex
Kortex: Yes Aditya?

User: Open YouTube
Action: Opens YouTube in the default browser.

User: Kortex
Kortex: Yes Aditya?

User: Play Skyfall
Action: Opens the saved Skyfall YouTube link.

User: Kortex
Kortex: Yes Aditya?

User: What is coding?
Action: Sends the question to the Groq-hosted AI model and speaks its response.
```

The example illustrates the intended interaction; actual
speech-recognition results and AI responses may vary.

## 10. Error handling and current limitations

The main loop handles several exceptions:

-   `UnknownValueError`: the speech service could not understand the
    audio; the program prints a message asking the user to repeat.
-   `RequestError`: the speech-recognition service returned an error;
    the program prints the service error.
-   General exceptions: other errors are printed so the loop can
    continue.

Current implementation limitations visible in the supplied code:

-   Wake-word detection is performed after speech has been recognized by
    Google's online speech-recognition service; it is not a dedicated
    offline wake-word engine.
-   The program needs an internet connection for Google speech
    recognition, gTTS, Groq, NewsAPI, and YouTube.
-   Website commands use simple substring matching, so the wording must
    contain the expected phrases.
-   The news feature speaks article titles but does not display a
    formatted news summary.
-   The news request does not currently handle non-200 responses with a
    user-facing message.
-   The code does not currently include a dedicated exit/stop voice
    command.
-   `speak()` uses a fixed temporary filename (`temp.mp3`), which may
    cause a conflict if multiple speech operations run at the same time.

## 11. Possible future improvements

-   Add a voice command such as "Kortex stop" to exit safely.
-   Add more websites and custom commands.
-   Add a graphical user interface.
-   Add better error messages for missing API keys and failed news
    requests.
-   Use a dedicated wake-word engine for more responsive activation.
-   Add more songs to `musicLibrary.py`.
-   Add configurable language and voice options.
-   Use a unique temporary audio filename and robust cleanup.
-   Add automated tests for command parsing and wake-word detection.

## 12. Summary

Kortex is a voice-controlled Python assistant that combines speech
recognition, command processing, browser automation, music lookup, news
retrieval, text-to-speech, and AI-generated answers. `main.py` controls
the assistant, `musicLibrary.py` stores saved YouTube music links, and
`client.py` provides a separate example for testing the Groq API
connection.
