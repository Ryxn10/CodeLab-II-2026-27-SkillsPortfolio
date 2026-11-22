from random import randint, choice
from tkinter import * 
from tkinter import messagebox

root = Tk()
root.title("Math Quiz")
root.config(bg="White")
root.geometry('400x400')

difficuty = None
score = 0
question_num = 0
total_questions = 10
attempt = 1
num1 = 0
num2 = 0
operation = "+"

answer_entry = None
feedback = None

frame1 = Frame(root,bg='white', padx=20, pady=20)
frame1.pack(expand=True, fill="both")

def clear_frame():
    for widget in frame1.winfo_children():
        widget.destroy()

def displayMenu():
    global score, question_num
    clear_frame()
    score = 0
    question_num = 0

    Label(frame1, text="DIFFICULTY LEVEL", font=("Roboto", 16, "bold"), bg="White").pack(pady=(20, 25))

    levels = [
        ("1. Easy", 1),
        ("2. Moderate", 2),
        ("3. Advanced", 3),
    ]

    for label_text, level_val in levels:
        Button(frame1, text=label_text, font=("Roboto", 12), width=24, pady=5, command=lambda lv=level_val: start_quiz(lv),).pack(pady=8)

def start_quiz(level):
    global difficuty
    difficuty = level
    next_question()

def randomInt(difficulty):
    if difficulty == 1:
        return randint(1, 9)
    elif difficulty == 2:
        return randint(10, 99)
    elif difficulty == 3:
        return randint(1000, 9999)

def decideOperation():
    return choice(["+", "-"])

def next_question():
    global question_num, attempt, num1, num2, operation

    if question_num >= total_questions:
        display_results()
        return
    
    question_num += 1
    attempt = 1 
    num1 = randomInt(difficuty)
    num2 = randomInt(difficuty)
    operation = decideOperation()

    displayProblem()

def displayProblem():
    global answer_entry, feedback
    clear_frame()

    frame2 = Frame(frame1, bg="White")
    frame2.pack(fill='x', pady=(0,30))

    Label(frame2, text=f"Question {question_num} of {total_questions}", font=("Roboto", 14), bg="White").pack(side='left')

    Label(frame2, text=f"Score: {score}", font=("Roboto", 14), bg="White").pack(side='right')

    problem_text= f"{num1} {operation} {num2}"
    Label(frame1, text=problem_text, font=("Roboto", 16), bg="White").pack(pady=20)

    answer_entry = Entry(frame1, font=("Roboto", 14), width=10, justify='center')
    answer_entry.pack(pady=8)
    answer_entry.focus_set()
    answer_entry.bind("<Return>", lambda event: check_submission())

    Button(frame1, text="Submit Answer", font=("Roboto", 12), width=16, command=check_submission).pack(pady=18)

    feedback = Label(frame1, text="", font=("Roboto", 12), bg="White")
    feedback.pack(pady=10)

def check_submission():
    input = answer_entry.get().strip()

    try:
        user_answer = int(input)
    except ValueError:
        feedback.config(text="Please enter a valid integer.", fg="red")
        answer_entry.delete(0, END)
        return

    correct_answer = num1 + num2 if operation == "+" else num1 - num2 

    isCorrect(user_answer, correct_answer)

def isCorrect(user_answer, correct_answer):
    global score, attempt

    if user_answer == correct_answer:
        points = 10 if attempt == 1 else 5 
        score += points 
        messagebox.showinfo("Correct!", f"Spot on! +{points} points awarded")
        next_question()
    else:
        if attempt == 1:
            attempt += 1
            feedback.config(text ="Incorrect. Try one more time!", fg="red")
            answer_entry.delete(0, END)
            answer_entry.focus_set()
        else:
            messagebox.showerror("Incorrect", f"Wrong again. THe correct answer was {correct_answer}.",)
            next_question
        
def get_rank(score):
    if score > 90:
        return "A+"
    elif score >= 80:
        return "A"
    elif score >= 70:
        return "B"
    elif score >= 60:
        return "C"
    elif score >= 50:
        return "D"
    return "F"

def display_results():
    clear_frame()
    rank=get_rank(score)

    Label(frame1, text="QUIZ COMPLETE", font=("Roboto", 16, "bold"), bg='White').pack(pady=(20,20))

    Label(frame1, text=f"Final Score: {score} / 100", font=("Roboto", 14), bg='White').pack(pady=6)

    Label(frame1, text=f"Rank: {rank}", font=("Roboto", 16), bg='White').pack(pady=(6,25))

    Label(frame1, text="Would you like to play again?", font=("Roboto", 11), bg='white').pack(pady=(0, 12))

    btn_frame = Frame(frame1, bg='White')
    btn_frame.pack()

    Button(btn_frame, text="Play Again", font=("Roboto", 11), width=12, command=displayMenu ).pack()

    Button(btn_frame, text="Exit", font=("Roboto, 11"), width=12, command=root.destroy).pack(side="left", padx=8)


displayMenu()
root.mainloop()

