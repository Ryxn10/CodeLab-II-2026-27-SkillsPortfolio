from tkinter import *
from tkinter import messagebox
import random
import os

root = Tk()
root.title("Alexa Joke Assistant")
root.geometry("500x360")
root.config(bg="#234567")
root.resizable(False, False)

# Global Variable
jokes = []
current_punchline = ""


def load_jokes(filepath):
    # To read txt file
    if not os.path.exists(filepath):
        messagebox.showerror("File Not Found", f"Could not find '{filepath}'.\nPlease ensure 'randomJokes.txt' exists.")
        return

    with open(filepath, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if "?" in line:
                setup, punchline = line.split("?", 1)
                jokes.append((setup.strip() + "?", punchline.strip()))

    if not jokes:
        messagebox.showwarning("Empty File", "No valid jokes found in randomJokes.txt.")


def tell_joke():
    # Selecting Random Jokes
    global current_punchline

    if not jokes:
        return

    setup, punchline = random.choice(jokes)
    current_punchline = punchline

    # Update labels
    setup_label.config(text=setup)
    punchline_label.config(text="")

    # Enable Show Punchline and Next Joke buttons
    punchline_btn.config(state=NORMAL)
    next_btn.config(state=NORMAL)


def show_punchline():
    # Displaying Punchline
    punchline_label.config(text=current_punchline)
    punchline_btn.config(state=DISABLED)


# Load jokes from resources folder
load_jokes("randomJokes.txt")

# --- UI Components ---
# Header Label
header_label = Label(root, text="Alexa Joke Teller", font=("Roboto", 20, "bold"), bg="#234567", fg="white")
header_label.pack(pady=(20, 10))

# Joke Setup Label
setup_label = Label(root, text="Click 'Alexa tell me a Joke' to start!", font=("Roboto", 14), bg="#234567", fg="white", wraplength=440, justify="center", height=3)
setup_label.pack(pady=(10, 5))

# Joke Punchline Label
punchline_label = Label(root, text="", font=("Roboto", 13, "italic"), bg="#234567", fg="white", wraplength=440, justify="center", height=2)
punchline_label.pack(pady=(5, 20))

# Button Frame for primary actions
btn_frame = Frame(root, bg="#234567")
btn_frame.pack(pady=5)

# Common styling dictionary for consistent white-outlined buttons
btn_style = {"font": ("Roboto", 12), "bg": "#234567", "fg": "white", "activebackground": "#1A334D", "activeforeground": "white", "disabledforeground": "#8FA6BC", "highlightbackground": "white", "highlightcolor": "white", "highlightthickness": 2, "bd": 1, "relief": SOLID}

# 1. "Alexa tell me a Joke" Button
alexa_btn = Button(btn_frame, text="Alexa tell me a Joke", width=20, command=tell_joke, **btn_style)
alexa_btn.grid(row=0, column=0, padx=10, pady=6)

# 2. "Show Punchline" Button
punchline_btn = Button(btn_frame, text="Show Punchline", width=16, state=DISABLED, command=show_punchline, **btn_style)
punchline_btn.grid(row=0, column=1, padx=10, pady=6)

# 3. "Next Joke" Button
next_btn = Button(btn_frame, text="Next Joke", width=20, state=DISABLED, command=tell_joke, **btn_style)
next_btn.grid(row=1, column=0, padx=10, pady=8)

# 4. "Quit" Button
quit_btn = Button(btn_frame, text="Quit", width=16, command=root.destroy, **btn_style)
quit_btn.grid(row=1, column=1, padx=10, pady=8)

root.mainloop()