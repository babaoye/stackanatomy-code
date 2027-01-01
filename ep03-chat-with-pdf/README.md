# Chat With Your PDFs for Free (RAG from scratch, Python + Gemini)

Code from the video "Chat With Your PDFs for FREE in Python". About 60 lines: read a PDF, cut it into
chunks, embed them, find the chunks closest to your question, and let Gemini answer from those only.

```bash
pip install google-genai pypdf numpy
# free key from https://aistudio.google.com (use a project with NO billing for the free tier)
$env:GEMINI_API_KEY = "paste-your-key"      # Windows PowerShell
export GEMINI_API_KEY="paste-your-key"      # Mac / Linux
python chat_pdf.py lease.pdf
```

Try: `When is rent due and what happens if I pay late?`, `Can I have a dog?`,
`Can I move out early?`, and a trick one: `What is the Wi-Fi password?` (it should say it doesn't know).

- `chat_pdf.py`: the whole app
- `lease.pdf`: a fictional sample lease to test with (any text PDF works; scanned images need OCR first)

Models: `gemini-embedding-001` for embeddings, `gemini-3.5-flash-lite` for answers (both free tier).
Note: `gemini-embedding-2` merges a list of texts into ONE vector, so use `-001` or embed one text at a time.
