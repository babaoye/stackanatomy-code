import os
import sys
import numpy as np
from pypdf import PdfReader
from google import genai
from google.genai import types

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"],
    http_options={"retry_options": {"attempts": 8}},
)
EMBED_MODEL = "gemini-embedding-001"
CHAT_MODEL = "gemini-3.5-flash-lite"


def load_chunks(path, size=800, overlap=200):
    text = "\n".join(page.extract_text() for page in PdfReader(path).pages)
    step = size - overlap
    return [text[i:i + size] for i in range(0, len(text), step)]


def embed(texts, task):
    result = client.models.embed_content(
        model=EMBED_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(task_type=task),
    )
    vectors = np.array([e.values for e in result.embeddings])
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


def search(question, vectors, k=3):
    q = embed([question], "RETRIEVAL_QUERY")[0]
    scores = vectors @ q
    return np.argsort(scores)[::-1][:k]


def answer(question, excerpts):
    prompt = (
        "Answer the question using only these excerpts from my document. "
        "Include any numbers, fees or conditions. "
        "If the answer is not in them, say you don't know.\n\n"
        + "\n---\n".join(excerpts)
        + f"\n\nQuestion: {question}"
    )
    reply = client.models.generate_content(model=CHAT_MODEL, contents=prompt)
    return reply.text


chunks = load_chunks(sys.argv[1])
vectors = embed(chunks, "RETRIEVAL_DOCUMENT")
print(f"Read {len(chunks)} chunks. Ask me anything about the document.")

while True:
    question = input("\nYou: ")
    if question.lower() == "quit":
        break
    best = search(question, vectors)
    print(f"  (using chunks {', '.join(str(i) for i in best)})")
    print("AI:", answer(question, [chunks[i] for i in best]))
