from tkinter import *
from tkinter import messagebox
import random
from PIL import Image, ImageTk
import os

#Initializing main window
root = Tk()
root.title("Math  Quiz")
root.geometry("400x400")
root.resizable(False, False)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
bg_raw = Image.open(os.path.join(BASE_DIR, "bg.jpg")).resize((400, 400), Image.LANCZOS)
bg_photo  = ImageTk.PhotoImage(bg_raw)

#Initializing global vatiables
difficulty = 1
score = 0
question_num = 0
attempt = 1
num1 = 0
num2 = 0
operation = ""
correct_answer = 0
time_left = 15
timer_id = None

#Configuring Difficulty
DIFFICULTY_SETTINGS = {
    #lowest, highest value, time per difficulty
    1: (1, 9, 15),
    2: (10, 99, 20),
    3: (1000, 9999, 30)
}

#Function to stop timer
def stopTimer():
    global timer_id
    if timer_id is not None:
        root.after_cancel(timer_id)
        timer_id = None
#Function to clear widgets from the window
def clearWindow():
    stopTimer()
    for widget in root.winfo_children():\
        widget.destroy()
    bg_label = Label(root, image=bg_photo)
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        

#Function to display difficulty menu at the start
def displayMenu():
    global score, question_num, attempt
    score = 0
    question_num = 0
    attempt = 1
    clearWindow()

    Label(root, text="MATHS QUIZ", font=("Roboto", 22, "bold"), bg="white", fg="gray15").pack(pady=(28,8))
    Label(root, text="DIFFICULTY LEVEL", font=("Roboto", 13, "bold"), bg="white", fg="royal blue").pack(pady=(6, 20))

    Button(root, text="1. Easy (Single Digit)", font=("Roboto", 11, "bold"), width=24, bg="alice blue", fg="gray15", activebackground="grey35", activeforeground="white", highlightbackground="white", highlightthickness="1", command=lambda: startQuiz(1)).pack(pady=7)
    Button(root, text="2. Moderate (Double Digit)", font=("Roboto", 11, "bold"), width=24, bg="alice blue", fg="gray15", activebackground="grey35", activeforeground="white", highlightbackground="white", highlightthickness="1", command=lambda: startQuiz(2)).pack(pady=7)
    Button(root, text="3. Advanced (4-Digit)", font=("Roboto", 11, "bold"), width=24, bg="alice blue", fg="gray15", activebackground="grey35", activeforeground="white", highlightbackground="white", highlightthickness="1", command=lambda: startQuiz(3)).pack(pady=7)

#Setting the chosen difficulty. Starting quiz
def startQuiz(selected_level):
    global difficulty
    difficulty = selected_level
    nextQuestion()

#Choosing values based on difficulty level chosen
def randomInt(level):
    min_val, max_val, _= DIFFICULTY_SETTINGS[level]
    return random.randint(min_val, max_val)

#Deciding operation using Random.choice
def decideOperation():
    return random.choice (["+", "-"])

#Displaying question or finishing quiz after 10 questions
def nextQuestion():
    global question_num, attempt, num1, num2, operation, correct_answer, time_left
    if question_num >= 10:
        displayResults()
        return
    
    question_num += 1
    attempt = 1
    num1 = randomInt(difficulty)
    num2 = randomInt(difficulty)
    operation = decideOperation()
    correct_answer = num1 + num2 if operation == "+" else num1 - num2 
    time_left = DIFFICULTY_SETTINGS[difficulty][2]

    displayProblem()

#Countdown timer using event loop
def countdown(timer_label, attempt_label, feedback_label, answer_entry):
    global time_left, timer_id, attempt
    if time_left > 0:
        timer_label.config(text=f"Time: {time_left}", fg="gray30" if time_left > 5 else "salmon")
        time_left -= 1
        timer_id = root.after(1000, lambda: countdown(timer_label, attempt_label, feedback_label, answer_entry))
    else:
        if attempt == 1:
            attempt = 2
            time_left = DIFFICULTY_SETTINGS[difficulty][2]
            attempt_label.config(text="Attempt 2 of 2 (Time Expired!)", fg="firebrick")
            feedback_label.config(text="Time up! One last chance for 5 poitns.", fg="firebrick")
            answer_entry.delete(0, END)
            timer_id = root.after(1000, lambda: countdown(timer_label, attempt_label, feedback_label, answer_entry))
        else:
            messagebox.showwarning("Time Up!", f"Out of time! The correct answer was {correct_answer}.")
            nextQuestion()

#Displaying question and accepting input from user
def displayProblem():
    clearWindow()

    status_frame = Frame(root, bg="white")
    status_frame.pack(fill="x", padx=20, pady=(20, 8))
    
    Label(status_frame, text=f"Q: {question_num}/10", font=("Roboto", 11, "bold"), bg="white", fg="gray30").pack(side='left')
    
    timer_label = Label(status_frame, text=f"Time: {time_left}", font=("Roboto", 11, "bold"), bg="white", fg="gray30")
    timer_label.pack(side="left", padx=52)

    Label(status_frame, text=f"Score: {score}", font=("Roboto", 11, "bold"), bg="white", fg="dark orange").pack(side='right')

    attempt_label = Label(root, text=f"Attempt {attempt} of 2", font=("Roboto", 11, "bold"), bg="white", fg="dark orange")
    attempt_label.pack(pady=(12, 4))

    Label(root, text=f"{num1} {operation} {num2} =", font=("Roboto", 24, "bold"), bg="white", fg="gray15").pack(pady=(16, 16))

    answer_entry = Entry(root, font=("Roboto", 15), width=13, justify="center", bg="white", fg="black", insertbackground="black")
    answer_entry.pack(pady=8)
    answer_entry.focus()

    feedback_label = Label(root, text="", font=("Roboto", 10, "bold"), bg="white", fg="firebrick")
    feedback_label.pack(pady=8)

    answer_entry.bind("<Return>", lambda event: checkSubmission(answer_entry, attempt_label, feedback_label))
    Button(root, text="Submit Answer", font=("Roboto", 11, "bold"), width=18, bg="sky blue", fg="black", activebackground="deep sky blue", activeforeground="black", highlightbackground="white", highlightthickness=1, command=lambda: checkSubmission(answer_entry, attempt_label, feedback_label)).pack(pady=8)

    countdown(timer_label, attempt_label, feedback_label, answer_entry)

#Validating user input and checking if it is correct
def checkSubmission(answer_entry, attempt_label, feedback_label):
    raw_input = answer_entry.get().strip()
    try:
        user_val = int(raw_input)
    except ValueError:
        feedback_label.config(text="Please enter a valid whole number.", fg="firebrick")
        answer_entry.delete(0, END)
        return
    isCorrect(user_val, answer_entry, attempt_label, feedback_label)

#To check if the user's answer is correct after validating
def isCorrect(user_answer, answer_entry, attempt_label, feedback_label):
    global score, attempt
    
    if user_answer == correct_answer:
        stopTimer()
        if attempt == 1:
            score += 10
            messagebox.showinfo("Correct!", "Spot on! +10 points.")
        else:
            score += 5
            messagebox.showinfo("Correct!", "Correct on your second attempt! +5 points.")
        nextQuestion()
    else:
        if attempt == 1:
            attempt = 2
            attempt_label.config(text ="Attempt 2 of 2", fg="firebrick")
            feedback_label.config(text="Incorrect! Try one more time for 5 points.", fg="firebrick")
            answer_entry.delete(0, END)
            answer_entry.focus()
        else:
            stopTimer()
            messagebox.showerror("Incorrect", f"Out of attempts! The correct answer was {correct_answer}.")
            nextQuestion()

#Creating a score for user after 10 questions
def displayResults():
    clearWindow()

    if score > 90:
        rank = "A+"
    elif score >= 80:
        rank = "A"
    elif score >= 70:
        rank = "B"
    elif score >= 60:
        rank = "C"
    elif score >= 50:
        rank = "D"
    else:
        rank = "F"    
    
    Label(root, text="QUIZ COMPLETE!", font=("Roboto", 20, "bold"), bg ="white", fg="gray15").pack(pady=(35, 12))
    Label(root, text=f"Final Score: {score} / 100", font=("Roboto", 20, "bold"), bg ="white", fg="gray30").pack(pady=8)
    Label(root, text=f"Rank: {rank}", font=("Roboto", 20, "bold"), bg ="white", fg="dark orange").pack(pady=(4,22))

    Label(root, text="Would you like to play again?", font=("Roboto", 20, "bold"), bg ="black", fg="gray30").pack(pady=(4, 14))

    btn_frame = Frame(root, bg="white")
    btn_frame.pack(pady=5)
    Button(btn_frame, text="Play Again!", font=("Roboto", 11, "bold"), width=13, bg="Light green", fg="black", activebackground="pale green", activeforeground="black", highlightbackground="white", highlightthickness=1, command=displayMenu).pack(side="left", padx=8)
    Button(btn_frame, text="Exit", font=("Roboto", 11, "bold"), width=13, bg="salmon", fg="black", activebackground="light coral", activeforeground="black", highlightbackground="white", highlightthickness=1, command=root.destroy).pack(side="left", padx=8)

displayMenu()
root.mainloop()

