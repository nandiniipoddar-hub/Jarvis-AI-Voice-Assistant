import speech_recognition as sr
import webbrowser
import pyttsx3
import musiclibrary
import requests
from google import genai
from gtts import gTTS
import pygame
import tempfile
import os
from dotenv import load_dotenv

recognizer = sr.Recognizer()
engine = pyttsx3.init()
newsapi = os.getenv("NEWS_API_KEY")
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def speak(text):
    engine = pyttsx3.init("sapi5")
    engine.setProperty("volume", 1.0)
    engine.setProperty("rate", 150)

    engine.say(text)
    engine.runAndWait()
    engine.stop()

def speak_gtts(text):
    tts = gTTS(text=text, lang="en")

    with tempfile.NamedTemporaryFile(
        suffix=".mp3", delete=False
    ) as f:
        filename = f.name

    tts.save(filename)

    pygame.mixer.init()
    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

    pygame.mixer.music.unload()
    os.remove(filename)

def ask_gemini(question):
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"""
            Answer the following question in 1-2 short sentences.
            Give only the direct answer. Avoid extra explanations.

            Question: {question}
            """
        )

        answer = response.text

        print(answer)
        speak_gtts(answer)

    except Exception as e:
        print("Gemini error:", e)
        speak_gtts("Sorry, I could not process your request.")

def processCommand(c):
    if "open google" in c.lower().strip():
        webbrowser.open("https://google.com")

    elif "open instagram" in c.lower().strip():
            webbrowser.open("https://www.instagram.com")

    elif "open youtube" in c.lower().strip():
            webbrowser.open("https://youtube.com")

    elif "open linkedin" in c.lower().strip():
            webbrowser.open("https://linkedin.com")

    elif c.lower().strip().startswith("play"):
         song=c.lower().split(" ",1)[1]

         if song in musiclibrary.music:
            link = musiclibrary.music[song]
            webbrowser.open(link)
         else:
            speak("Sorry, song not found")

    elif "news" in c.lower().strip():
        r = requests.get(
            "https://newsapi.org/v2/top-headlines?country=us",
            params={"apiKey": newsapi}
        )

        data = r.json()

        if data["status"] == "ok":
            articles = data["articles"]

            news_text = "Here are the latest news headlines. "

            for article in articles[:5]:
                print(article["title"])
                news_text += article["title"] + ". "

            speak_gtts(news_text)

        else:
            speak_gtts("Sorry, news is not available")

    else:
         ask_gemini(c)

          
             
if __name__ == "__main__":
    speak_gtts("Initializing jarvis......")

    while True:
        r = sr.Recognizer()

        print("recognizing...")
        try:
            with sr.Microphone() as source:
                print("listening....")
                audio = r.listen(source)

            word = r.recognize_google(audio)
            print(word)

            if "jarvis" in word.lower().strip():
                speak_gtts("Yaa")

                with sr.Microphone() as source:
                    print("jarvis active....")
                    audio = r.listen(source)
                    command = r.recognize_google(audio)

                    if "stop" in command.lower().strip():
                        speak_gtts("Going to sleep")
                        break

                    processCommand(command)

        except Exception as e:
            print("error; {0}".format(e))