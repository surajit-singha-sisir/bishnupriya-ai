# Corpus folders — use this order

These folders are deliberately numbered. Do not mix source PDFs, OCR output, and model-training data.

| Folder | Put here | Git status |
|---|---|---|
| `00_original_books/` | Untouched original PDFs. Keep as your archive/reference. | Ignored; never commit books. |
| `01_ocr_pdfs/` | OCR-completed, searchable PDFs. Upload these to the app/API, not the originals. | Ignored. |
| `02_extracted_pages/` | Automatically generated page-level JSON text from the OCR PDFs. | Ignored. |
| `03_reviewed_text/` | Human-corrected, approved text. This will be created by the review editor. | Ignored. |
| `04_training_data/` | Clean JSONL files created only from approved text: continued pretraining, chat SFT. | Ignored except examples. |
| `05_evaluation/` | Human-written held-out tests. Never include this text in training. | Ignored. |
| `metadata/` | Book catalogue and source/rights information. | Templates tracked; your actual catalogue ignored. |

## Your immediate workflow

1. Put an untouched scan in `00_original_books/`.
2. OCR it externally and save the new searchable PDF in `01_ocr_pdfs/` using the same base filename plus `_ocr`.
3. Upload the OCR PDF in the web app. The API copies it into `01_ocr_pdfs/` and writes extracted pages into `02_extracted_pages/`.
4. Correct and approve extracted text (the review-editor milestone).
5. Export only approved text to `04_training_data/`.

Example:

```text
00_original_books/bishnupriya_byakoron.pdf
01_ocr_pdfs/bishnupriya_byakoron_ocr.pdf
02_extracted_pages/<document-id>.json
03_reviewed_text/<document-id>.json
04_training_data/continued_pretraining.jsonl
```
