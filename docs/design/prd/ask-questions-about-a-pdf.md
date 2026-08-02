# Ask questions about a PDF

**Feature:** Document ingestion — PDF

**Given** the user has uploaded a PDF, including one containing scanned (image-only) pages
**When** they ask a question about its contents
**Then** the assistant answers using the extracted text (via OCR where the PDF has no text layer), grounded in the document rather than general knowledge
