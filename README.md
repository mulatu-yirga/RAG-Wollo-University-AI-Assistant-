# Wollo University AI Assistant

A local question-answering assistant for approved Wollo University documents such as the Senate Legislation. It finds the relevant passages in the documents and writes an answer from them, with the source shown. It runs on one Windows 11 PC using [Ollama](https://ollama.com), [ChromaDB](https://www.trychroma.com) and [LangChain](https://www.langchain.com). After the one-time downloads it needs no internet connection, and documents are never sent to an outside service.

## Screenshot

![Wollo University AI Assistant answering a question about teaching load](docs/images/app-screenshot.png)

*Sample output. The assistant answers from the Senate Legislation and shows its source. Always check the answer against the cited text.*

> **Status:** pilot for a single user on one PC. It has not been load tested, and answers must always be checked against the cited source.

## How it works

1. **Extract:** `src/extract_documents.py` reads the source files in `data/raw` and writes plain text files to `data/processed`.
2. **Build the knowledge base:** `src/build_knowledge_base.py` splits the text into chunks, converts each chunk into a vector and stores the vectors in a local ChromaDB database in `chroma_db`.
3. **Answer:** `src/rag_engine.py` retrieves the chunks closest to a question and asks a local model to answer using only that text. `src/app.py` is the chat window and `src/ask.py` is the command-line version.

## Project structure

```text
.
├── data/
│   ├── raw/                      Source documents (not uploaded to GitHub)
│   └── processed/                Extracted text (not uploaded to GitHub)
├── docs/images/                  Screenshots used in this README
├── src/
│   ├── app.py                    Chat window
│   ├── ask.py                    Command-line questions
│   ├── build_knowledge_base.py   Builds the ChromaDB index
│   ├── config.py                 Settings
│   ├── extract_documents.py      Converts raw documents to text
│   └── rag_engine.py             Retrieval and answer generation
├── chroma_db/                    The index (created on first build, not uploaded)
├── requirements.txt              Python packages
└── README.md                     This file
```

## Requirements

- Windows 11, 64-bit, with about 20 GB of free disk space
- 8 GB RAM minimum; 16 GB recommended
- Python 3.14 (the version used in development), Git and Ollama
- The Ollama models named in `src/config.py`

## Setup

Run each command in PowerShell, one line at a time.

**1. Get the project.**

```powershell
git clone https://github.com/mulatu-yirga/RAG-Wollo-University-AI-Assistant-.git C:\wollo-rag
cd C:\wollo-rag
```

**2. Create the Python environment and install the packages.**

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and activate again. The prompt starts with `(.venv)` while the environment is active.

**3. Install Ollama and download the models.** Download the installer from [ollama.com/download](https://ollama.com/download), then pull each model listed in `src/config.py`:

```powershell
ollama pull MODEL-NAME
ollama list
```

## Usage

Run these in `C:\wollo-rag` with the environment active.

**1. Add your documents** to `data/raw` using File Explorer.

**2. Extract the text:**

```powershell
python src/extract_documents.py
```

**3. Build the knowledge base:**

```powershell
python src/build_knowledge_base.py
```

**4. Start the assistant** in the browser:

```powershell
streamlit run src/app.py
```

Or ask questions in the terminal:

```powershell
python src/ask.py
```

Repeat steps 2 and 3 whenever the documents change. Make sure Ollama is running before you start the assistant.

## Configuration

Settings such as the model names and file locations are in `src/config.py`. After changing the embedding model, delete the `chroma_db` folder and rebuild the knowledge base.

## Privacy and security

- Everything runs on the local PC. Documents and questions go only to the Ollama server on the same machine.
- Keep Ollama on its default local address. Do not expose it on the campus network; the local server has no login.
- `data/raw`, `data/processed` and `chroma_db` are excluded from this repository by `.gitignore`. The index stores the text of the documents.
- Only use approved documents. Get written approval before adding personal data, and never commit student or staff records, passwords or tokens. Ethiopia's Personal Data Protection Proclamation No. 1321/2024 applies even when data is processed locally.
- Always read `git status` before a commit.

## Limitations

- One user per PC. There is no login, no per-user permissions and no logging.
- Only extracted text is used. Tables, figures and scanned pages without text are not understood.
- Answers can be wrong or incomplete. Check each answer against the cited source.
- Speed depends on the hardware. Without a GPU, larger models can be slow.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `ollama` or `py` not recognised | Open a new PowerShell window |
| Connection refused to `127.0.0.1:11434` | Start Ollama from the Start menu |
| Model not found | Run `ollama pull` with the exact name from `src/config.py` |
| `ModuleNotFoundError` | Activate `.venv`, then run `pip install -r requirements.txt` |
| Answers miss facts that are in the documents | Rebuild the knowledge base after deleting `chroma_db` |

## Updating the project

```powershell
git pull
pip install -r requirements.txt
```

To publish your own changes:

```powershell
git status
git add .
git commit -m "Describe the change in one line"
git push
```

## Contact

Mulatu Yirga, Information Technology, Wollo University.
