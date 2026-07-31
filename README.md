# Bishnupriya Manipuri Language Model Lab

A private, fine-tuning-first workspace for building a Bishnupriya Manipuri language corpus and chatbot. This project deliberately does **not** use RAG for chatbot answers. PDFs are converted into a reviewed corpus, exported as training data, and then used for continued pretraining and supervised fine-tuning (SFT).

## What is included

- **Vue 3 + TypeScript + Tailwind + SCSS** personal dashboard
- **FastAPI + Python** corpus API
- PDF text extraction with PyMuPDF, with an explicit OCR-needed status for scanned PDFs
- Text cleaning, page-preserving passages, review states, and JSONL export
- A starter SFT dataset format and an adapter-training plan

## Quick start

### API
```bash
cd services/api
python -m venv .venv
source .venv/bin/activate # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Web
```bash
cd apps/web
npm install
npm run dev
```
Open the printed Vite address (normally `http://localhost:5173`). The web app uses `http://localhost:8000` by default; set `VITE_API_URL` to change it.

## Corpus workflow

1. Upload a PDF in **Library**.
2. The API extracts embedded text and creates page-linked passages.
3. A scanned PDF is marked `needs_ocr`; run OCR first, then re-ingest its text.
4. Review/correct passages before approving them.
5. Export approved passages to `corpus/04_training_data/continued_pretraining.jsonl`.
6. Create reviewed conversational examples in `corpus/training/sft_chat.jsonl`.
7. Use `training/train_lora.py` in a GPU environment for continued pretraining; keep raw PDFs and data private if required.

## Important

- Raw books are not automatically good training data. Correct OCR and remove repeated headers/footers, tables of contents, bad scans, and duplicates.
- Only train on material you have permission to use.
- Fine-tuning should be evaluated by fluent Bishnupriya Manipuri speakers.
- Hugging Face Spaces are good for the eventual private chat interface. Train models on a GPU environment, then upload a private model/adaptor repository.

## OCR milestone

The API now has a local OCR endpoint for scanned PDFs:

```bash
POST /documents/{document_id}/ocr?language=ben+eng
```

It renders each page at 300 DPI and runs Tesseract. The supplied API Dockerfile installs `tesseract-ocr-ben` and `tesseract-ocr-eng`. `ben` is a starting point for Bengali-script Bishnupriya material; it is not a Bishnupriya-specific OCR model. Every OCR result must be reviewed before it is exported for model training.
