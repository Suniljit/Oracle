# Query a spreadsheet in natural language

**Feature:** Conversational Q&A over tabular data

**As a** user, **I want** to ask natural-language questions about a spreadsheet I've uploaded, **so that** I can get computed answers without writing formulas or queries myself

**Given** the user has uploaded an Excel or CSV file
**When** they ask a natural-language question requiring computation over the data (e.g. a sum, filter, or group-by)
**Then** the assistant returns a correct computed answer, not just a description of the file's structure

**Note:** the mechanism (SQL generation, MCP server, in-memory dataframe query, etc.) is a Technical Design Document decision — out of scope for this story.
