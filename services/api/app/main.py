from __future__ import annotations
import json, re, shutil, uuid
from datetime import datetime, timezone
from pathlib import Path
import fitz
import pytesseract
from PIL import Image
from io import BytesIO
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

ROOT = Path(__file__).resolve().parents[3]
CORPUS = ROOT / "corpus"
UPLOADS, PROCESSED = CORPUS / "01_ocr_pdfs", CORPUS / "02_extracted_pages"
CATALOG = CORPUS / "catalog.json"
for folder in (UPLOADS, PROCESSED): folder.mkdir(parents=True, exist_ok=True)
if not CATALOG.exists(): CATALOG.write_text("[]", encoding="utf-8")

OCR_DPI = 300

app = FastAPI(title="Bishnupriya Model Lab API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])

def read_catalog(): return json.loads(CATALOG.read_text(encoding="utf-8"))
def write_catalog(items): CATALOG.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
def normalise(text: str) -> str:
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
def title_from(filename: str) -> str: return Path(filename).stem.replace("_", " ").replace("-", " ")

@app.get("/health")
def health(): return {"ok": True}

@app.get("/documents")
def documents(): return list(reversed(read_catalog()))

@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF.")
    document_id = str(uuid.uuid4())
    target = UPLOADS / f"{document_id}.pdf"
    with target.open("wb") as out: shutil.copyfileobj(file.file, out)
    try:
        pdf = fitz.open(target)
        pages, total_chars = [], 0
        for number, page in enumerate(pdf, start=1):
            text = normalise(page.get_text("text"))
            total_chars += len(text)
            if text: pages.append({"page": number, "text": text})
        page_count = len(pdf)
    except Exception as error:
        target.unlink(missing_ok=True)
        raise HTTPException(400, f"Could not read PDF: {error}")
    # Threshold avoids calling a scanned one 'ready' merely because page numbers were extracted.
    status = "ready_for_review" if total_chars >= max(300, page_count * 40) else "needs_ocr"
    record = {"id":document_id,"filename":file.filename,"title":title_from(file.filename),"pages":page_count,"status":status,"created_at":datetime.now(timezone.utc).isoformat(),"characters_extracted":total_chars}
    (PROCESSED / f"{document_id}.json").write_text(json.dumps({"document":record,"pages":pages}, ensure_ascii=False, indent=2), encoding="utf-8")
    catalog=read_catalog(); catalog.append(record); write_catalog(catalog)
    return record

@app.get("/documents/{document_id}/pages")
def pages(document_id: str):
    path=PROCESSED / f"{document_id}.json"
    if not path.exists(): raise HTTPException(404, "Document not found")
    return json.loads(path.read_text(encoding="utf-8"))

@app.post("/documents/{document_id}/ocr")
def ocr_document(document_id: str, language: str = "ben+eng"):
    """OCR a scanned PDF with local Tesseract. Bengali is the baseline because
    Bishnupriya Manipuri books in this collection are commonly Bengali script.
    Human review is still required before any training export.
    """
    source = UPLOADS / f"{document_id}.pdf"
    processed = PROCESSED / f"{document_id}.json"
    if not source.exists() or not processed.exists():
        raise HTTPException(404, "Document not found")
    try:
        available = pytesseract.get_languages(config="")
    except pytesseract.TesseractNotFoundError:
        raise HTTPException(503, "Tesseract is not installed. Run this API in the supplied Docker image or install Tesseract with Bengali language data.")
    missing = [x for x in language.split('+') if x not in available]
    if missing:
        raise HTTPException(422, f"Missing Tesseract language data: {', '.join(missing)}")
    pdf = fitz.open(source)
    pages=[]
    try:
        for number, page in enumerate(pdf, start=1):
            pix = page.get_pixmap(dpi=OCR_DPI, alpha=False)
            image = Image.open(BytesIO(pix.tobytes("png")))
            text = normalise(pytesseract.image_to_string(image, lang=language, config="--oem 1 --psm 6"))
            pages.append({"page": number, "text": text, "ocr": True, "review_status": "unreviewed"})
    finally:
        pdf.close()
    data=json.loads(processed.read_text(encoding="utf-8"))
    data["pages"] = pages
    data["document"]["status"] = "ready_for_review"
    data["document"]["ocr_language"] = language
    data["document"]["characters_extracted"] = sum(len(x["text"]) for x in pages)
    processed.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    catalog=read_catalog()
    for i, row in enumerate(catalog):
        if row["id"] == document_id: catalog[i] = data["document"]
    write_catalog(catalog)
    return {"id": document_id, "status": "ready_for_review", "pages_ocrd": len(pages), "review_required": True}
