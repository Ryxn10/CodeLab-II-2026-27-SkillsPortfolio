from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk
import random
import json
import os

#initilizing main window
root = Tk()
root.title("Alexa - Joke Assistant")
root.geometry("400x400")
root.resizable(False, False)

#Loading Image for application background
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
bg_raw = Image.open(os.path.join(BASE_DIR, "bg2.jpg")).resize((400,400), Image.LANCZOS)
bg_photo = ImageTk.PhotoImage(bg_raw)

bg_label = Label(root, image=bg_photo)
bg_label.place(x=0, y=0, relwidth=1, relheight=1)

#Loading randomJokes.txt file
JOKES_PATH = os.path.join(BASE_DIR, "randomJokes.txt")
#Saving Favourite jokes to Favourite.json
FAVOURITES_PATH = os.path.join(BASE_DIR, "favourites.json")

#initializing global variables
all_jokes = []
remaining_jokes = []
favourites = []
fav_index = 0
favourites_mode = False
current_setup = ""
current_punchline = ""
jokes_told = 0

#Function to load the jokes
def loadJokes():
    parsed_jokes = []
    try:
        with open(JOKES_PATH, "r") as file:
            for line in file:
                clean_line = line.strip()
                if "?" in clean_line:
                    setup_part, puncline_part = clean_line.split("?", 1)
                    parsed_jokes.append((setup_part.strip() + "?", puncline_part.strip()))
    except OSError as err:
                messagebox.showerror("File Error", f"Could not load randomJokes.txt:\n{err}")
    return parsed_jokes

#Function to load favourite jokes from .json file
def loadFavourites():
    if not os.path.exists(FAVOURITES_PATH):
        return []
    try:
        with open(FAVOURITES_PATH, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []

#Function to allow user to favourite jokes to a .json file
def saveFavourites():
    try:
        with open(FAVOURITES_PATH, "w",) as file:
            json.dump(favourites, file, indent=4)
    except OSError as err:
        messagebox.showerror("Save Error", f"Could not save favourites.json:\n {err}")

#Function to check if the displayed joke is already in favourites
def isCurrentFavourited():
    return any(item["setup"] == current_setup for item in favourites)

#Function to refresh Favourite toggle button appearance and count
def updateFavouriteUI():
    view_fav_btn.config(text=f"Favourites ({len(favourites)})")
    if isCurrentFavourited():
        fav_btn.config(text="Favourited", bg="plum1", fg="black")
    else:
        fav_btn.config(text="Favourite", bg="lavender", fg="gray15")

#Function to add or remove active joke from favourite.json
def toggleFavourites():
    global favourites, fav_index
    if not current_setup:
        return
    
    if isCurrentFavourited():
        favourites = [item for item in favourites if item["setup"] != current_setup]
        saveFavourites()
        #If the user is in favourites mode and list becomes empty, return to normal mode
        if favourites_mode and not favourites:
            messagebox.showinfo("Favourites Empty", "No Favourite  jokes left. Returning to all jokes.")
            exitFavouriteMode()
            return
        elif favourites_mode:
            fav_index = fav_index % len(favourites)
            displayFavouriteJoke()
            return
    else:
        favourites.append({"setup": current_setup, "punchline": current_punchline})
        saveFavourites()

    updateFavouriteUI()

#Function to switch into favourites-only mode
def enterFavouriteMode():
    global favourites_mode, fav_index
    if not favourites:
        messagebox.showinfo("No favourites", "You haven't favourited any jokes yet!")
        return
    
    favourites_mode = True
    fav_index = 0 
    tell_btn.pack_forget()
    punchline_btn.place(x=58, y=252)
    next_btn.place(x=207, y=252)
    fav_btn.place(x=58, y=292)
    view_fav_btn.place(x=207, y=292)
    mode_btn.config(text="All Jokes", bg="sky blue", command=exitFavouriteMode)
    displayFavouriteJoke()

#Function to return back to random jokes
def exitFavouriteMode():
    global favourites_mode
    favourites_mode = False
    mode_btn.config(text=f"Favourites ({len(favourites)})", bg="thistle", command=enterFavouriteMode)
    getNextJoke()

#Function to display the current joke in Favourite mode
def displayFavouriteJoke():
    global current_setup, current_punchline
    item = favourites[fav_index]
    current_setup = item["setup"]
    current_punchline = item["punchline"]

    counter_label.config(text=f"Favourites Mode: {fav_index + 1} of {len(favourites)}", fg="purple4")
    setup_label.config(text=current_setup, fg="gray15")
    punchline_label.config(text="")

    punchline_btn.config(state=NORMAL, bg="gold", fg="black")
    next_btn.config(text="Next Fav", command=nextFavouriteJoke)
    updateFavouriteUI()
    mode_btn.config(text="All Jokes", bg="sky blue", command=exitFavouriteMode)

#Function to cycle to the next saved favourite joke
def nextFavouriteJoke():
    global fav_index
    if not favourites:
        exitFavouriteMode()
        return
    fav_index = (fav_index + 1) % len(favourites)
    displayFavouriteJoke()

#Function to select a random non-repeaating joke from the .txt
def getNextJoke():
    global remaining_jokes, current_setup, current_punchline, jokes_told

    if not all_jokes:
        messagebox.showwarning("No Jokes", "No Valid jokes were found in randomJokes.txt")
        return
    
    if not remaining_jokes:
        remaining_jokes = all_jokes.copy()
        random.shuffle(remaining_jokes)
    
    current_setup, current_punchline = remaining_jokes.pop()
    jokes_told += 1

    counter_label.config(text=f"Jokes Told: {jokes_told} | Deck Left: {len(remaining_jokes)}", fg="gray40")
    setup_label.config(text=current_setup, fg="gray15")
    punchline_label.config(text="")

    tell_btn.pack_forget()
    punchline_btn.config(state=NORMAL, bg="gold", fg="black")
    next_btn.config(text="Next Joke", command=getNextJoke)
    punchline_btn.place(x=58, y=252)
    next_btn.place(x=207, y=252)
    fav_btn.place(x=58, y=292)
    view_fav_btn.place(x=207, y=292) 
    updateFavouriteUI()
    mode_btn.config(text=f"Favourites ({len(favourites)})", bg="thistle", command=enterFavouriteMode)

#Function to reveal the punchline before the setup text
def showPunchline():
    if current_punchline:
        punchline_label.config(text=current_punchline)
        punchline_btn.config(state=DISABLED, bg="light grey", fg="gray40")

# -- Creating the UI Layout --

#Header
Label(root, text="ALEXA JOKE ASSISTANT", font=("Roboto", 18, "bold"), bg="white", fg="royal blue").pack(pady=(18, 2))
counter_label = Label(root, text="Ready when you are!", font=("Roboto", 10, "bold"), bg="white", fg="gray40")
counter_label.pack(pady=(0, 10))

#Creating card frame to display setup and punchline
joke_frame = Frame(root, bg="alice blue", highlightbackground="light steel blue", highlightthickness=1, width=350, height=155)
joke_frame.pack(padx=25, pady=4)
joke_frame.pack_propagate(False)

setup_label = Label(joke_frame, text='Click "Alexa tell me a joke" below to begin!', font=("Roboto", 12, "bold"), bg="alice blue", fg="gray30", wraplength=320, justify="center")
setup_label.pack(expand=True, pady=(12, 4), padx=12)

punchline_label = Label(joke_frame, text="", font=("Roboto", 12, "italic"), bg="alice blue", fg="dark green", wraplength=320, justify="center")
punchline_label.pack(expand=True, pady=(4, 12), padx=12)

tell_btn = Button(root, text="Alexa tell me a joke", font=("Roboto", 12, "bold"), width=22, bg="sky blue", fg="black", activebackground="deep sky blue", activeforeground="black", command=getNextJoke)
tell_btn.pack(pady=(14, 6))

launch_fav_btn = Button(root, text="View Saved Favourites", font=("Roboto", 10, "bold"), width=22, bg="thistle", fg="black", activebackground="plum2", activeforeground="black", command=lambda: [launch_fav_btn.pack_forget(), enterFavouriteMode()])
launch_fav_btn.pack(pady=4)

#First Row Buttons
punchline_btn = Button(root, text="Show Punchline", font=("Roboto", 10, "bold"), width=15, bg="gold", fg="black", activebackground="orange", activeforeground="black", command=showPunchline )
next_btn = Button(root, text="Next Joke", font=("Roboto", 10, "bold"), width=14, bg="light green", fg="black", activebackground="pale green", activeforeground="black", command=getNextJoke)


#Second Row buttons
fav_btn = Button(root, text=" Favourite", font=("Roboto", 10, "bold"), width=15, bg="lavender", fg="gray15", command=toggleFavourites)
view_fav_btn = Button(root, text="Favourites (0)", font=("Roboto", 10, "bold"), width=14, bg="thistle", fg="black", command=enterFavouriteMode)
mode_btn = view_fav_btn

#Hiding launch_fav_btn once main joke cycle starts
orig_getNextJoke = getNextJoke
def startMainCycle():
    launch_fav_btn.pack_forget()
    orig_getNextJoke()

tell_btn.config(command=startMainCycle)

#Creating Quit button at the bottom
Button(root, text="Quit", font=("Roboto", 10, "bold"), width=12, bg="salmon", fg="black", activebackground="light coral", activeforeground="black", command=root.destroy).pack(side="bottom", pady=12)

#Launch Application
all_jokes = loadJokes()
favourites = loadFavourites()
launch_fav_btn.config(text=f"View Saved Favourites ({len(favourites)})")
root.mainloop()