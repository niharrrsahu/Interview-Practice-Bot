# Interview Practice Bot
# Upload a resume PDF. The app makes interview questions from it
# and saves them in a small database, so you can practise them one by one.

import re
import sqlite3

import requests
import streamlit as st
from pypdf import PdfReader

MODEL = "qwen3:8b"  # free model, runs on the laptop with Ollama


# Open the database and make the table
def open_db(path):
    db = sqlite3.connect(path)
    db.execute(
        "CREATE TABLE IF NOT EXISTS questions ("
        "id INTEGER PRIMARY KEY, "
        "question TEXT UNIQUE, "
        "answer TEXT, "
        "done INTEGER DEFAULT 0)"
    )
    return db


# Save one question. The same question is not saved twice
def add_question(db, question, answer):
    db.execute(
        "INSERT OR IGNORE INTO questions (question, answer) VALUES (?, ?)",
        (question, answer),
    )
    db.commit()


# Get the questions that are not done yet
def get_pending(db):
    rows = db.execute(
        "SELECT id, question, answer FROM questions WHERE done = 0 ORDER BY id"
    )
    return rows.fetchall()


# Mark one question as done
def mark_done(db, question_id):
    db.execute("UPDATE questions SET done = 1 WHERE id = ?", (question_id,))
    db.commit()


# Delete all the questions
def clear_all(db):
    db.execute("DELETE FROM questions")
    db.commit()


# Read the text of the resume
def read_resume(file):
    text = ""
    for page in PdfReader(file).pages:
        text += page.extract_text() + "\n"
    return text.strip()


# Send one message to the AI and get the reply
def ask_ai(prompt):
    reply = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "think": False,
            "stream": False,
            "options": {"temperature": 0, "num_ctx": 8192},
        },
        timeout=300,
    )
    reply.raise_for_status()
    return reply.json()["message"]["content"]


# Ask the AI for questions, then split its reply into (question, answer)
def make_questions(resume):
    reply = ask_ai(
        "Write 8 short and easy interview questions from the resume below. "
        "Ask only about the internship and the projects, nothing else. "
        "Ask what the person did, how they did it, what tool they used and what they found. "
        "Do not ask why, or what they learned, because the resume may not say it. "
        "Say 'you' in the question. "
        "After each question, write a short answer that starts with 'I'. "
        "Use only the facts in the resume. "
        "Never say a skill was used in a project or internship if that part does not mention it. "
        "Use simple English. Write each one as Q: and A:, with no bold text.\n\n"
        f"Resume:\n{resume}"
    )
    return re.findall(r"Q:\s*(.+?)\s*\n\s*A:\s*(.+)", reply)


# Answer one question from the resume
def answer_question(resume, question):
    return ask_ai(
        "Answer the question using only the resume below. "
        "Use simple English and 1 to 3 short sentences. "
        "If the answer is not in the resume, say only: This is not in the resume.\n\n"
        f"Resume:\n{resume}\n\nQuestion: {question}"
    )


# The screen
def main():
    st.title("Interview Practice Bot")
    st.write("Upload your resume, make questions from it, and practise them.")
    db = open_db("practice.db")

    file = st.file_uploader("Upload your resume (PDF)", type="pdf")
    resume = read_resume(file) if file else ""
    if file and not resume:
        st.warning("This PDF has no text. It may be a scanned photo.")

    make = st.button("Make questions", disabled=not resume)
    question = st.text_input("Or ask something about the resume")
    ask = st.button("Ask", disabled=not resume)

    try:
        if make:
            with st.spinner("Making questions..."):
                for new_question, new_answer in make_questions(resume):
                    add_question(db, new_question, new_answer)
        if ask and question:
            with st.spinner("Reading the resume..."):
                st.info(answer_question(resume, question))
    except requests.RequestException:
        st.error("The AI did not reply. Check that Ollama is running.")

    rows = get_pending(db)
    st.subheader(f"Left to practise: {len(rows)}")
    for question_id, saved_question, saved_answer in rows:
        with st.expander(saved_question):
            st.write(saved_answer)
            if st.button("Done", key=question_id):
                mark_done(db, question_id)
                st.rerun()

    if rows and st.button("Clear all"):
        clear_all(db)
        st.rerun()


if __name__ == "__main__":
    main()
