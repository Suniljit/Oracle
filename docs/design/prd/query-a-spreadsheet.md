# Query a spreadsheet in natural language

**Feature:** Conversational Q&A over tabular data

**Given** the user has uploaded an Excel or CSV file
**When** they ask a natural-language question requiring computation over the data (e.g. a sum, filter, or group-by)
**Then** the assistant returns a correct computed answer, not just a description of the file's structure

**Note:** the mechanism (SQL generation, MCP server, in-memory dataframe query, etc.) is a Technical Design Document decision — out of scope for this story.
