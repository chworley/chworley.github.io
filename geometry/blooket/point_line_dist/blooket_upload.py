"""
Upload a folder of image questions (q001.png, q002.png, ...) into a Blooket set.

Works for both kinds of sets the generators make:
  * typed answer:     each line of sols.txt is the answer, e.g.  "153"
  * multiple choice:  each line is four choices and the correct number,
                      e.g.  "corresponding,vertical,alternate interior,same-side exterior,1"

Before running:
  1. Open the Blooket set editor in your browser, zoomed to 100%, window just
     small enough that the side bar is hidden (the positions below assume this).
  2. Set the options in SETTINGS below.
  3. Optional but wise after a Blooket interface change: set CHECK_POSITIONS = True
     and run once. The mouse visits every position without clicking, so you can
     see whether each one still lands on the right button.
  4. Run it. To stop at any time, slam the mouse into a corner of the screen.

Image file names are pasted through the clipboard (PASTE_FILE_NAME), because
the file dialog's search-as-you-type can swallow typed keys ("q002.png" came
out as "q2.png"). Text with characters pyautogui can't type (like "√") is
pasted too.

Needs: pyautogui   (pip install pyautogui)
       pyperclip   (pip install pyperclip)
"""
import os
import time

import pyautogui as pag

# ============================== SETTINGS ===================================
FOLDER = "point_line_distance_typed"   # folder with q001.png ... and sols.txt
MODE = "typed"                         # "mc" (multiple choice) or "typed"
QUESTION_TEXT = "What is the distance from point P to the line?"   # used unless FOLDER has a questions.txt
START = 88                              # first question number to upload (to resume after a stop)
COUNT = None                           # how many to upload (None = all the rest)
SWITCH_TYPE_FIRST = False               # Blooket remembers the last question type: switch only if the
                                       # last question added was the other type
CHECK_POSITIONS = False                # True = just move the mouse over each position, no clicks
TYPE_FULL_PATH = False                 # False = type just "q001.png": upload one image by hand from
                                       # FOLDER first, so the file dialog opens there. True = type the
                                       # whole path, which works from any folder
PASTE_FILE_NAME = True                 # True = paste the image file name (reliable). False = type it
DIALOG_WAIT = 5                      # seconds to wait for the file dialog to open before typing the
                                       # file name (raise it if names get typed into the wrong place)
# ===========================================================================

pag.FAILSAFE = True     # mouse in a screen corner stops the script. KEEP THIS TRUE
pag.PAUSE = 2         # wait after each pyautogui action

# ---- screen positions (browser at 100%, just small enough for no side bar) ----
switch_win_pos = pag.Point(420, 896)
add_q_pos = pag.Point(414, 659)
qt_pos = pag.Point(582, 470)            # question text box (not needed now: it's focused after "add")
MC_to_type_pos = pag.Point(192, 316)    # question type menu, when currently multiple choice
TA_pos = pag.Point(250, 405)            # ...then "typed answer"
type_to_MC_pos = pag.Point(204, 418)    # question type menu, when currently typed answer
MC_pos = pag.Point(247, 457)            # ...then "multiple choice"
Image_pos = {"typed": pag.Point(188, 563), "mc": pag.Point(188, 464)}   # "add image" moves with the question type
Upload_a_File_pos = {"typed": pag.Point(428, 828), "mc": pag.Point(436, 771)}
Open_pos = pag.Point(954, 443)          # "Open" in the file dialog
Answer_pos = pag.Point(491, 750)        # typed-answer box
A_pos = [pag.Point(290, 664), pag.Point(640, 667), pag.Point(285, 851), pag.Point(629, 855)]   # choice boxes
Ac_pos = [pag.Point(131, 645), pag.Point(482, 647), pag.Point(136, 828), pag.Point(475, 834)]  # "correct" checks
Save_pos = {"typed": pag.Point(664, 414), "mc": pag.Point(687, 320)}


def type_text(text):
    """Type plain text; paste anything with symbols like √ that pyautogui can't type."""
    if text.isascii():
        pag.typewrite(text, interval=0)
    else:
        import pyperclip
        pyperclip.copy(text)
        pag.hotkey("ctrl", "v")


def read_lines(folder, name):
    with open(os.path.join(folder, name), "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def read_answers(folder):
    return read_lines(folder, "sols.txt")


def read_questions(folder, count):
    """One question per picture from questions.txt if the folder has one,
    otherwise QUESTION_TEXT for every picture."""
    if os.path.exists(os.path.join(folder, "questions.txt")):
        return read_lines(folder, "questions.txt")
    return [QUESTION_TEXT] * count


def check_positions():
    """Visit every position slowly, without clicking, and say what it should be."""
    named = [("switch window", switch_win_pos), ("add question", add_q_pos),
             ("MC -> type menu", MC_to_type_pos), ("typed answer", TA_pos),
             ("type -> MC menu", type_to_MC_pos), ("multiple choice", MC_pos),
             ("image (typed)", Image_pos["typed"]), ("image (MC)", Image_pos["mc"]), ("upload a file (typed)", Upload_a_File_pos["typed"]), ("upload a file (MC)", Upload_a_File_pos["mc"]), ("open (file dialog)", Open_pos),
             ("answer box (typed)", Answer_pos)]
    named += [("choice %d" % (k + 1), p) for k, p in enumerate(A_pos)]
    named += [("correct check %d" % (k + 1), p) for k, p in enumerate(Ac_pos)]
    named += [("save (typed)", Save_pos["typed"]), ("save (MC)", Save_pos["mc"])]
    for name, p in named:
        print("%-20s %s" % (name, p))
        pag.moveTo(p, duration=0.6)
        time.sleep(1.2)


def upload():
    sols = read_answers(FOLDER)
    questions = read_questions(FOLDER, len(sols))
    last = len(sols) if COUNT is None else min(len(sols), START - 1 + COUNT)
    print("Uploading questions %d to %d from %s (%s). Starting in 5 seconds..." % (START, last, FOLDER, MODE))
    time.sleep(5)
    pag.click(switch_win_pos)
    need_switch = SWITCH_TYPE_FIRST
    for i in range(START - 1, last):
        image = "q{:03d}.png".format(i + 1)
        if TYPE_FULL_PATH:
            image = os.path.abspath(os.path.join(FOLDER, image))
        ans = sols[i]

        pag.click(add_q_pos)
        type_text(questions[i])

        if need_switch:
            if MODE == "typed":
                pag.click(MC_to_type_pos); pag.click(TA_pos)
            else:
                pag.click(type_to_MC_pos); pag.click(MC_pos)
            need_switch = False

        pag.click(Image_pos[MODE])
        pag.click(Upload_a_File_pos[MODE])
        time.sleep(DIALOG_WAIT)
        if PASTE_FILE_NAME:
            import pyperclip
            pyperclip.copy(image)
            pag.hotkey("ctrl", "a")     # clear anything already in the name box
            pag.hotkey("ctrl", "v")
        else:
            pag.typewrite(image, interval=0.05)
        time.sleep(0.5)
        pag.click(Open_pos)

        if MODE == "typed":
            pag.click(Answer_pos)
            type_text(ans)
        else:
            parts = ans.split(",")
            choices, correct = parts[:4], int(parts[4])
            for pos, text in zip(A_pos, choices):
                pag.click(pos)
                type_text(text)
            pag.click(Ac_pos[correct - 1])

        pag.click(Save_pos[MODE])
        print("saved question %d" % (i + 1))
        time.sleep(7)


if __name__ == "__main__":
    print("Mouse is at", pag.position())
    if CHECK_POSITIONS:
        check_positions()
    else:
        upload()
