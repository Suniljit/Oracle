# Oracle

A personal chatbot that runs entirely on your own Mac. Answers stream in from a
local model run with [MLX](https://github.com/ml-explore/mlx-lm), so there is no
Ollama to install, and chats are saved in SQLite.

## What you need

- A Mac with Apple Silicon
- [uv](https://docs.astral.sh/uv/) and Node.js 22.12 or later

## Run it

```sh
make setup   # once, and again after pulling
make dev
```

Then open <http://localhost:5180>. Ctrl-C stops it.

The model is `mlx-community/gemma-4-E4B-it-qat-4bit`, about 7 GB. It is the same
download Scribe uses, so if you have Scribe's summary model it is not fetched
again. It stays in memory while Oracle runs. To try another MLX chat model:

```sh
ORACLE_MODEL=mlx-community/<name> make dev
```

Chats are stored in `backend/data/oracle.db`.

## How it fits together

- `backend/`: FastAPI and Pydantic AI. It starts `mlx_lm server` as a child
  process on a private local port and streams answers in the AI SDK's protocol.
- `frontend/`: React, Vite, Tailwind and the AI SDK's `useChat`.

`make check` runs lint, tests and the front end build.
