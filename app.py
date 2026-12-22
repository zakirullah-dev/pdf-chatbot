import uuid

import chromadb
import gradio as gr

from ask import ask
from chunk_pdf import load_chunks

db = chromadb.EphemeralClient()

EXAMPLES = [
    "How many days do I have to return shoes?",
    "How much is express delivery?",
    "Do you sell gift cards?",
]

THEME = gr.themes.Soft(
    primary_hue="emerald",
    neutral_hue="slate",
    font=["Segoe UI", "system-ui", "sans-serif"],
)

CSS = """
.gradio-container {max-width: 1120px !important; margin: auto !important;}
#title h1 {font-size: 30px; margin-bottom: 4px;}
#title p {font-size: 16px; opacity: 0.75;}
#status {padding: 12px 14px; border-radius: 10px; border: 1px solid var(--border-color-primary);}
footer {display: none !important;}
"""


def read_pdf(path):
    if path is None:
        return None, "Upload a PDF to start.", []

    chunks = load_chunks(path)
    if not chunks:
        return None, "**No text found.** This PDF may be a scan.", []

    name = f"pdf-{uuid.uuid4().hex}"
    collection = db.create_collection(name, metadata={"hnsw:space": "cosine"})
    collection.add(
        ids=[f"chunk-{i}" for i in range(len(chunks))],
        documents=[chunk["text"] for chunk in chunks],
        metadatas=[{"page": chunk["page"]} for chunk in chunks],
    )
    pages = max(chunk["page"] for chunk in chunks)
    return name, f"**Ready.** {pages} pages read. Ask your first question.", []


def show_question(question, history):
    if not question.strip():
        return "", history
    return "", history + [{"role": "user", "content": question}]


def show_answer(history, name):
    if not history or history[-1]["role"] != "user":
        return history

    content = history[-1]["content"]
    question = content if isinstance(content, str) else content[0]["text"]

    if not name:
        reply = "Please upload a PDF first."
    else:
        try:
            reply = ask(question, db.get_collection(name))
        except Exception as error:
            print("Error:", error)
            reply = "Sorry, something went wrong. Please try again."

    return history + [{"role": "assistant", "content": reply}]


with gr.Blocks(title="PDF Chatbot") as page:
    name = gr.State()
    gr.Markdown(
        "# Ask your PDF\nAnswers come only from your document, with page numbers.",
        elem_id="title",
    )

    with gr.Row():
        with gr.Column(scale=1, min_width=280):
            pdf = gr.File(label="Your PDF", file_types=[".pdf"], type="filepath", height=170)
            status = gr.Markdown("Upload a PDF to start.", elem_id="status")
            gr.Markdown("**Try asking**")
            example_buttons = [
                gr.Button(text, size="sm", variant="secondary") for text in EXAMPLES
            ]

        with gr.Column(scale=2, min_width=420):
            chat = gr.Chatbot(
                show_label=False,
                height=460,
                buttons=[],
                placeholder="### Upload a PDF, then ask a question",
            )
            with gr.Row():
                question = gr.Textbox(
                    show_label=False,
                    placeholder="Type your question",
                    scale=5,
                )
                send = gr.Button("Send", variant="primary", scale=1, min_width=90)

    pdf.change(read_pdf, inputs=pdf, outputs=[name, status, chat])

    for start in (question.submit, send.click):
        start(show_question, [question, chat], [question, chat]).then(
            show_answer, [chat, name], chat
        )

    for button in example_buttons:
        button.click(show_question, [button, chat], [question, chat]).then(
            show_answer, [chat, name], chat
        )

if __name__ == "__main__":
    page.launch(theme=THEME, css=CSS)
