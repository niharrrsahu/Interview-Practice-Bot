# Interview Practice Bot

A small Generative AI app, made in Python, to practise interview questions from your own resume.

You upload your resume as a PDF. The app reads it, asks a large language model (LLM) to write 8 questions and answers from it, and saves them in a SQLite database. You practise them one by one and press Done. You can also ask your own question about the resume.

The model is Qwen3 8B. It runs on your laptop with Ollama, so your resume is not sent to any website.

![The app with 8 questions made from the sample resume](screenshot.png)

## Where Generative AI is used

- **Making questions:** the model reads the resume and writes new questions with short answers.
- **Answering:** you type a question, and the model answers it from the resume.

In both places the prompt tells the model to use only the facts in the resume. If you ask something that is not there, it is told to say "This is not in the resume."

## Made with

Python, Streamlit (the page), Ollama and Qwen3 8B (the AI), SQLite (saving the questions), pypdf (reading the PDF).

## How it works

1. `read_resume` takes the text out of the PDF.
2. `make_questions` sends that text to the model with a prompt, and splits the reply into questions and answers.
3. `QuestionBook` is a class that saves the questions in SQLite. The same question is not saved twice.
4. The page shows only the questions that are not done yet.

## Example

From `sample_resume.pdf`, it made this question:

> Q: What did you do in the Library Management project?
> A: I made a system that saves books and members and shows which books are late.

## The database

One table, `questions`, with `id`, `question`, `answer` and `done`. The app uses CREATE, INSERT, SELECT, UPDATE and DELETE.

## How to run

You need Python and [Ollama](https://ollama.com).

```
ollama pull qwen3:8b
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address localhost
```

Upload `sample_resume.pdf` (a made-up resume) or your own. The first question can take a minute or two, because the model has to load.

## Limits

- The AI can still write something that is not in the resume, so check every answer before you learn it.
- Scanned PDFs do not work, because they have no text.
- It does not check your spoken answer.
