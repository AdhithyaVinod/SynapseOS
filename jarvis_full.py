import customtkinter as ctk
import speech_recognition as sr
import pyttsx3
import threading
import datetime
import os
import json
import ollama

# ========================
# 🔊 Voice
# ========================
engine = pyttsx3.init()
engine.setProperty('rate', 165)

def speak(text):
    print("Jarvis:", text)
    engine.say(text)
    engine.runAndWait()

# ========================
# 🧠 Load File Index
# ========================
def load_index():
    try:
        with open("file_index.json", "r") as f:
            return json.load(f)
    except:
        return {}

file_index = load_index()

# ========================
# 🧠 Usage Learning
# ========================
USAGE_FILE = "usage.json"

def load_usage():
    try:
        with open(USAGE_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_usage(data):
    with open(USAGE_FILE, "w") as f:
        json.dump(data, f, indent=2)

usage_data = load_usage()

# ========================
# 🧠 AI (with fallback)
# ========================
def ask_ai(prompt):
    try:
        response = ollama.chat(
            model='llama3',
            messages=[{"role": "user", "content": prompt}]
        )
        return response['message']['content']
    except:
        try:
            response = ollama.chat(
                model='phi',
                messages=[{"role": "user", "content": prompt}]
            )
            return response['message']['content']
        except:
            return "AI is not responding right now."

# ========================
# 🎤 Voice Input
# ========================
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        status_label.configure(text="Listening...")
        app.update()
        audio = r.listen(source)

    try:
        return r.recognize_google(audio).lower()
    except:
        return ""

# ========================
# 🌐 Web
# ========================
def open_web(query):
    sites = {
        "youtube": "https://youtube.com",
        "spotify": "https://open.spotify.com",
        "google": "https://google.com"
    }

    for key, url in sites.items():
        if key in query:
            os.system(f"start {url}")
            usage_data[key] = usage_data.get(key, 0) + 1
            save_usage(usage_data)
            return f"Opening {key}"

    return None

# ========================
# ⚙️ Apps
# ========================
def open_apps(query):
    apps = {
        "chrome": "start chrome",
        "notepad": "notepad",
        "calculator": "calc",
        "cmd": "start cmd",
        "vscode": "code",
        "explorer": "explorer",
        "word": "start winword",
        "excel": "start excel"
    }

    for key, cmd in apps.items():
        if key in query:
            os.system(cmd)
            usage_data[key] = usage_data.get(key, 0) + 1
            save_usage(usage_data)
            return f"Opening {key}"

    return None

# ========================
# 📂 Smart Learning Search
# ========================
def smart_open(query):
    query = query.lower()

    best_match = None
    best_score = -1

    for name, path in file_index.items():
        if query in name:
            score = usage_data.get(name, 0)
            if score > best_score:
                best_score = score
                best_match = (name, path)

    if best_match:
        name, path = best_match
        try:
            os.startfile(path)
            usage_data[name] = usage_data.get(name, 0) + 1
            save_usage(usage_data)
            return f"Opening {name}"
        except:
            return "Error opening application"

    return "I couldn't find anything"

# ========================
# 🧠 Suggestions
# ========================
def suggest_apps():
    if not usage_data:
        return "I’m still learning your habits."

    sorted_apps = sorted(usage_data.items(), key=lambda x: x[1], reverse=True)
    top = [app for app, _ in sorted_apps[:3]]

    return f"You usually open: {', '.join(top)}"

# ========================
# ⚙️ Command Execution
# ========================
def execute(command):

    if "time" in command:
        return f"The time is {datetime.datetime.now().strftime('%H:%M')}"

    elif "exit" in command:
        os._exit(0)

    elif "suggest" in command:
        return suggest_apps()

    elif "open" in command:
        query = command.replace("open", "").strip()

        result = open_web(query)
        if result:
            return result

        result = open_apps(query)
        if result:
            return result

        return smart_open(query)

    elif any(op in command for op in ["+", "-", "*", "/"]):
        try:
            return f"The answer is {eval(command)}"
        except:
            return "Calculation error"

    else:
        return ask_ai(command)

# ========================
# 💬 UI
# ========================
def add_message(sender, msg):
    chat_box.insert("end", f"{sender}: {msg}\n\n")
    chat_box.see("end")

def process_voice():
    text = listen()

    if text:
        add_message("You", text)

        status_label.configure(text="Thinking...")
        app.update()

        reply = execute(text)

        add_message("Jarvis", reply)
        speak(reply)

    status_label.configure(text="Idle")

def start_listening():
    threading.Thread(target=process_voice).start()

def send_text():
    text = user_input.get()
    user_input.delete(0, "end")

    if text:
        add_message("You", text)

        status_label.configure(text="Thinking...")
        app.update()

        reply = execute(text)

        add_message("Jarvis", reply)
        speak(reply)

# ========================
# 🎨 UI
# ========================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

app = ctk.CTk()
app.title("Jarvis AI")
app.geometry("720x620")

ctk.CTkLabel(app, text="JARVIS", font=("Arial", 34, "bold")).pack(pady=10)

chat_box = ctk.CTkTextbox(app, width=680, height=420)
chat_box.pack(pady=10)

status_label = ctk.CTkLabel(app, text="Idle")
status_label.pack()

ctk.CTkButton(app, text="🎤 Speak", command=start_listening).pack(pady=10)

user_input = ctk.CTkEntry(app, width=520)
user_input.pack(pady=5)

ctk.CTkButton(app, text="Send", command=send_text).pack()

add_message("Jarvis", "I'm learning your habits. Try opening apps or ask 'suggest'.")

app.mainloop()