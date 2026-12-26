"""
Name: Maryam Haider | Roll No: 2025-CYS-24
"""

import re
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, confusion_matrix

import os, sys

# The program looks for the dataset in these places (first one found is used):
#   1. same folder as this .py file   2. current folder   3. sample_data/ (Colab)
# It also accepts the name "emails - emails.csv" (the name after download).
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
NAMES = ["emails.csv", "emails - emails.csv"]
FOLDERS = [HERE, os.getcwd(), os.path.join(HERE, "sample_data"), "sample_data"]
CSV_PATH = next((os.path.join(f, n) for f in FOLDERS for n in NAMES
                 if os.path.exists(os.path.join(f, n))), None)
if CSV_PATH is None:
    sys.exit("emails.csv not found. Put emails.csv in the SAME folder as this "
             "python file (" + HERE + ") and run again.")
print("Using dataset:", CSV_PATH)

# TASK A: Train and test the model

# Step 1: load the data, skip bad rows, remove missing values
df = pd.read_csv(CSV_PATH, on_bad_lines="skip")
print("Size before cleaning:", df.shape)
df = df.dropna()
print("Size after cleaning :", df.shape)
print("\nFirst 5 rows (first 6 columns):")
print(df.iloc[:5, :6])

# Step 2: separate inputs (X) and answers (y); drop the ID column
X = df.drop(columns=["Email No.", "Prediction"])   # 3000 word-count columns
y = df["Prediction"]                                # 1 = Spam, 0 = Not Spam

# Step 3: 80% train / 20% test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Step 4: MultinomialNB, because the features are word COUNTS
model = MultinomialNB()

# Step 5: train
model.fit(X_train, y_train)

# Step 6: predict the test emails and check accuracy
y_pred = model.predict(X_test)
print("\nNumber of test emails:", len(y_test))
print("Accuracy:", round(accuracy_score(y_test, y_pred) * 100, 2), "%")

# Step 7: first 5 actual vs predicted
print("\nFirst 5 actual vs predicted:")
for actual, pred in zip(y_test.values[:5], y_pred[:5]):
    print("  Actual =", actual, "  Predicted =", pred)

# Step 8: confusion matrix
cm = confusion_matrix(y_test, y_pred)
tn, fp, fn, tp = cm.ravel()
print("\nConfusion matrix:")
print("                 Pred NotSpam   Pred Spam")
print(f"Actual NotSpam   {tn:8d}   {fp:10d}")
print(f"Actual Spam      {fn:8d}   {tp:10d}")
print(f"TP={tp}  TN={tn}  FP={fp}  FN={fn}")

# Extra analysis


# 1. How many spam / not spam, and the priors
n_spam = int((y == 1).sum())
n_ham = int((y == 0).sum())
total = len(y)
print("\nSpam emails    :", n_spam)
print("Not Spam emails:", n_ham)
print(f"P(Spam)     = {n_spam}/{total} = {n_spam / total:.4f}")
print(f"P(Not Spam) = {n_ham}/{total} = {n_ham / total:.4f}")

# 2. Different test sizes
print("\nTest size | Test emails | Accuracy")
for ts in [0.1, 0.2, 0.3, 0.4]:
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=ts, random_state=42)
    m = MultinomialNB().fit(Xtr, ytr)
    acc = accuracy_score(yte, m.predict(Xte)) * 100
    print(f"   {int(ts * 100):>3}%   |    {len(yte):>5}    |  {acc:.2f}%")

# 3. Top 10 spam words and top 10 normal words
# log P(word | Spam) - log P(word | Not Spam): big positive = spam word
diff = model.feature_log_prob_[1] - model.feature_log_prob_[0]
order = np.argsort(diff)
print("\nTop 10 SPAM words:")
for i in order[::-1][:10]:
    print(f"  {X.columns[i]:12s} {diff[i]:.2f}")
print("\nTop 10 NOT-SPAM words:")
for i in order[:10]:
    print(f"  {X.columns[i]:12s} {diff[i]:.2f}")

# TASK B: The spam checker
vocab = list(X.columns)                      # the 3000 words, in training order
word_index = {w: i for i, w in enumerate(vocab)}


def check_text(text):
    """Turn typed text into 3000 word counts and classify it."""
    words = re.findall(r"[a-z0-9']+", text.lower())   # lowercase and split
    counts = np.zeros(len(vocab), dtype=int)
    found = {}
    for w in words:
        if w in word_index:                  # words outside the dataset are ignored
            counts[word_index[w]] += 1
            found[w] = found.get(w, 0) + 1

    if not found:
        print("Known words found : none")
        print("Result            : Cannot decide (no word exists in the dataset)")
        return

    proba = model.predict_proba(pd.DataFrame([counts], columns=vocab))[0]
    # model.classes_ is [0, 1] so proba[0] = Not Spam, proba[1] = Spam
    result = "Spam" if proba[1] > proba[0] else "Not Spam"
    print("Known words found :", found)
    print(f"Not Spam probability : {proba[0] * 100:.2f} %")
    print(f"Spam probability     : {proba[1] * 100:.2f} %")
    print("Result               :", result)

# TASK C: Testing with the 9 inputs (inputs 8 and 9 are written by me)
TEST_INPUTS = [
    "free",
    "meeting",
    "money",
    "enron",
    "xyzzy",
    "Congratulations you have won a free prize, click here to claim your money now",
    "Hi team, please find the attached report for tomorrow's meeting",
    "Free viagra pills! Click here to buy cheap meds online now, limited offer, order today",   # my spam email
    "Hi Daren, please find the attached volumes for the HPL meter, let me know if you have any questions",  # my normal email
]


def run_task_c():
    print("\n=== Task C: Testing ===")
    for n, text in enumerate(TEST_INPUTS, 1):
        print(f"\n#{n}  Enter a word or a complete email: {text}")
        check_text(text)
    print("\n" + "=" * 60)


def run_checker():
    print("\n=== Spam Checker ===")
    while True:
        text = input("Enter a word or a complete email (type quit to stop): ")
        if text.strip().lower() == "quit":
            print("Goodbye!")
            break
        check_text(text)
        print()


if __name__ == "__main__":
    run_task_c()      # Task C: the 9 test inputs run automatically
    run_checker()     # Task B: now you can type your own text (quit to stop)