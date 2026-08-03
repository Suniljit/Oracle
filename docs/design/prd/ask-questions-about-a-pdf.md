# Ask questions about a PDF

**Feature:** Document ingestion — PDF

**As a** user, **I want** to ask questions about a PDF I've uploaded, **so that** I can get answers grounded in that document instead of searching it myself

**Given** the user has uploaded a PDF, including one containing scanned (image-only) pages
**When** they ask a question about its contents
**Then** the assistant answers using the extracted text (via OCR where the PDF has no text layer), grounded in the document rather than general knowledge
