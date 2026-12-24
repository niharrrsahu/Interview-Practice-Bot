# Interview Practice Bot

A small Python app to practise interview questions from your own resume.

You upload your resume as a PDF. The app reads it, asks an AI model to make 8 questions from it, and saves them in a SQLite database. You practise them one by one and press Done. You can also ask your own question about the resume.

The AI model runs on your laptop with Ollama, so your resume is not sent to any website.

## How it works

1. `read_resume` takes the text out of the PDF.
2. `make_questions` sends that text to the AI with clear instructions, and splits the reply into questions and answers.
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
