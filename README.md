# PDF Chatbot

Ask questions about a PDF. The chatbot answers only from the document, gives the page number, and says "I don't know" when the answer is not there.

![Screenshot of the chatbot](pdf-chatbot-new-design.png)

## Features

- Upload a PDF and chat with it in the browser
- Page number with each answer
- Two checks against made-up answers: a search distance limit, and instructions to use only the document text
- A repeatable test script with 12 questions, including 5 the bot should refuse

## How it works

1. `pypdf` reads the text page by page.
2. The text is split into pieces of about 300 characters, each with its page number.
3. ChromaDB stores the pieces and finds the 3 closest in meaning to the question.
4. If even the best match is too far away, the bot says "I don't know" without calling the language model.
5. Otherwise, OpenAI writes a short answer from those pieces only.

## Test result

12 of 12 test questions passed on the sample handbook. This is a small test on one short document, not a promise of accuracy on every PDF.

Run it yourself with `uv run evaluate.py`.

## Run it

You need [uv](https://docs.astral.sh/uv/) and an OpenAI API key.

```bash
uv sync
echo "OPENAI_API_KEY=your-key-here" > .env
uv run search.py    # builds the sample database, needed once
uv run app.py
```

Open http://127.0.0.1:7860 and upload `data/store_handbook.pdf`.

## Limits

- Scanned PDFs do not work, because they contain images instead of text.
- Each question is answered separately, so follow-up questions need full details.
- The matching pieces of text are sent to OpenAI. Do not upload private documents.
- There is no login. It is a local demo, not a public service.

## Built with

Python, ChromaDB, OpenAI API, LangChain text splitters, pypdf and Gradio.

## Sample data

`data/store_handbook.pdf` is a sample policy handbook for a fictional shoe shop, so the demo contains no real company or customer information.
