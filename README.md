# Wollo Local RAG

Ask questions about your own documents and get answers that cite the source file and page. The system runs entirely on one Windows 11 PC using [Ollama](https://ollama.com), [ChromaDB](https://www.trychroma.com) and [LangChain](https://www.langchain.com). After the one-time downloads it needs no internet connection, and your documents are never sent to an outside service.

> \*\*Status:\*\* pilot for a single user on one PC, command line only. It has not been load tested, and answers must always be checked against the cited source page.

## Contents

* [How it works](#how-it-works)
* [Requirements](#requirements)
* [Installation](#installation)
* [Adding documents and asking questions](#adding-documents-and-asking-questions)
* [Configuration](#configuration)
* [Project structure](#project-structure)
* [Amharic and other languages](#amharic-and-other-languages)
* [Privacy and security](#privacy-and-security)
* [Limitations](#limitations)
* [Troubleshooting](#troubleshooting)
* [Updating the project](#updating-the-project)
* [Contact](#contact)

## How it works

1. **Indexing (`ingest.py`).** Reads every PDF, Word, text and Markdown file in the `documents` folder, splits the text into chunks of about 1000 characters, turns each chunk into a vector with the `bge-m3` embedding model, and stores the vectors in a local ChromaDB database (`chroma\_db`).
2. **Asking (`ask.py`).** Turns your question into a vector, retrieves the 4 closest chunks, and gives them to a local chat model (`qwen3.5:4b` by default) with an instruction to answer only from that text. The answer cites the passages as \[1], \[2], and the program lists each passage's file name and page number.

Re-running `ingest.py` is safe. It skips unchanged files, re-indexes edited files and removes files you deleted from the folder.

## Requirements

|Item|Requirement|
|-|-|
|Operating system|Windows 11, 64-bit|
|Disk space|About 20 GB free (software plus models)|
|Memory|8 GB RAM minimum; 16 GB recommended|
|GPU|Optional. NVIDIA driver 551.61 or newer if you use an NVIDIA card|
|Software|Python 3.13, Ollama, Git|
|Models|`qwen3.5:4b` (chat, 3.3 to 4.0 GB) and `bge-m3` (embeddings, 1.2 GB)|

Model choice by PC (planning estimates, not benchmarks; time one real question on your own PC):

|PC|Chat model|
|-|-|
|8 GB RAM, no GPU|`qwen3.5:2b`|
|16 GB RAM|`qwen3.5:4b` (default)|
|16 GB or more RAM and a GPU with 8 GB or more VRAM|`qwen3.5:9b`|

## Installation

Run each command in PowerShell, one line at a time.

### 1\. Install Python 3.13

```powershell
winget install 9NQ7512CXL7T
py install 3.13
py -V:3.13 --version
```

This installs the Python install manager, then Python 3.13. If an older Python launcher is installed, remove it first, because both use the `py` command.

### 2\. Install Ollama

Download `OllamaSetup.exe` from [ollama.com/download](https://ollama.com/download) and run it. No Administrator rights are needed. Ollama then runs in the background at `http://localhost:11434`.

Optional settings (user environment variables; quit and restart Ollama afterwards):

* `OLLAMA\_MODELS`: folder for downloaded models, useful if drive C: is small, for example `D:\\ollama\\models`.
* `OLLAMA\_NO\_CLOUD=1`: turns off Ollama's cloud features.

### 3\. Download the models

```powershell
ollama pull qwen3.5:4b
ollama pull bge-m3
ollama list
```

### 4\. Install Git and get the project

```powershell
winget install --id Git.Git -e
```

Close PowerShell, open a new window, then:

```powershell
git clone https://github.com/YOUR-USERNAME/wollo-local-rag.git C:\\wollo-rag
cd C:\\wollo-rag
```

Use a short local path outside OneDrive, so file syncing cannot lock the database files.

### 5\. Create the Python environment and install packages

```powershell
py -V:3.13 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip check
```

If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and activate again. On a university-managed PC, ask the ICT office if policy prevents this.

`pip check` should print `No broken requirements found.` The prompt starts with `(.venv)` while the environment is active.

## Adding documents and asking questions

1. Copy your files into the `documents` folder. Subfolders are fine. Supported types: `.pdf`, `.docx`, `.txt`, `.md`.
2. Build or update the index:

```powershell
   python ingest.py
   ```

   Each file reports `indexed`, `unchanged`, `removed`, `NO TEXT` or `FAILED`. The last line shows the total number of chunks.

3. Ask questions:

```powershell
   python ask.py
   ```

   Type your question at the `>` prompt and `exit` to quit.

After a restart, make sure Ollama is running, then:

```powershell
cd C:\\wollo-rag
.\\.venv\\Scripts\\Activate.ps1
python ingest.py
python ask.py
```

`python ingest.py` is only needed when files in `documents` have changed.

## Configuration

All settings are in `config.py`.

|Setting|Default|Meaning|
|-|-|-|
|`DOCS\_DIR`|`documents`|Folder scanned for files|
|`DB\_DIR`|`chroma\_db`|Folder where ChromaDB saves the index|
|`COLLECTION`|`wollo\_docs`|Name of the ChromaDB collection|
|`OLLAMA\_URL`|`http://127.0.0.1:11434`|Address of the Ollama server|
|`CHAT\_MODEL`|`qwen3.5:4b`|Model that writes the answers|
|`EMBED\_MODEL`|`bge-m3`|Model that turns text into vectors|
|`CHUNK\_SIZE`|`1000`|Characters per chunk|
|`CHUNK\_OVERLAP`|`150`|Characters shared by neighbouring chunks|
|`TOP\_K`|`4`|Chunks sent to the chat model|
|`NUM\_CTX`|`8192`|Context window in tokens|

**Delete the `chroma\_db` folder and run `python ingest.py` again** after changing `EMBED\_MODEL`, `CHUNK\_SIZE` or `CHUNK\_OVERLAP`. Unchanged files are skipped, so old chunks would otherwise stay in the index.

To use a smaller or larger chat model, change `CHAT\_MODEL` and run `ollama pull` for the new name.

## Project structure

```text
wollo-rag/
├── ask.py             Question loop: retrieve, answer, list sources
├── config.py          All settings
├── ingest.py          Reads files, splits, embeds, stores
├── store.py           Opens the ChromaDB collection
├── requirements.txt   Pinned package versions
├── README.md          This file
├── documents/         Your files (not uploaded to GitHub)
└── chroma\_db/         The index (created on first run, not uploaded)
```

## Amharic and other languages

`bge-m3` supports more than 100 languages, and the text splitter also breaks on the Ethiopic full stop (።). The answer prompt tells the model to reply in the language of the question. Amharic retrieval and answer quality have **not been tested**, and the chat model's Amharic writing may be weak. Test with your own Amharic questions and judge the results before relying on them.

PDFs that use older non-Unicode Amharic fonts extract as garbled Latin characters. Convert them to Unicode text first. If characters show as boxes in the terminal, use Windows Terminal with an Ethiopic font such as Ebrima.

## Privacy and security

* Everything runs on the local PC. Documents and questions go only to Ollama at `127.0.0.1`.
* Keep Ollama on its default address. Do not set `OLLAMA\_HOST=0.0.0.0` on a campus network; the local Ollama server has no login.
* The `chroma\_db` folder stores the text of your documents. Anyone who can use the PC account can read it. Turn on device encryption where available.
* `documents/` and `chroma\_db/` are excluded from this repository by `.gitignore`. Read the `git status` list before every commit, and never commit student or staff records, passwords or tokens.
* Start with public material such as handbooks and course outlines. Get written approval before indexing personal data. Ethiopia's Personal Data Protection Proclamation No. 1321/2024 applies to personal data even when it is processed locally; check with the university's legal or ICT office.
* Prompt injection is possible: a document can contain text that tries to steer the model. The prompt tells the model to treat document text as reference material only, but this is not a guarantee.

## Limitations

* One user per PC, command line only. There is no login, no per-user document permissions and no logging, so it is not ready to be a shared service.
* Scanned PDFs contain no text and are reported as `NO TEXT`. Run OCR on them first.
* Tables, figures and images inside documents are not understood. Only extracted text is indexed.
* Word and text files count as one page, so their source line always says page 1.
* Answers can be wrong or incomplete. The listed passages show what was retrieved, not that the answer is correct.
* Response speed depends on your hardware. Without a GPU, larger models can be slow.

## Troubleshooting

|Symptom|Fix|
|-|-|
|`ollama` or `py` not recognised|Open a new PowerShell window; reinstall if it persists|
|Connection refused or error from `127.0.0.1:11434`|Start Ollama from the Start menu|
|Errors when a campus proxy is configured|Run `$env:NO\_PROXY="localhost,127.0.0.1"` before the script|
|Model not found|Run `ollama pull` with the exact name from `config.py`|
|`ModuleNotFoundError`|Activate `.venv`, then run `pip install -r requirements.txt`|
|`NO TEXT` during indexing|The PDF is scanned; run OCR first|
|Very slow or out of memory|Use `qwen3.5:2b`, set `TOP\_K = 3`, close other programs|
|Answers miss facts that are in the files|Check the retrieved passages, adjust the chunk settings, delete `chroma\_db` and re-index|
|Check whether the GPU is used|Run `ollama ps` while a model is loaded|

Ollama logs are in `%LOCALAPPDATA%\\Ollama`.

## Updating the project

To get the latest code from GitHub:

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

\## Screenshot



!\[Wollo University AI Assistant answering a question about teaching load](docs/images/app-screenshot.png)



\*Sample output. The assistant answers from the Senate Legislation and shows its source. Always check the answer against the cited text.\*

## Contact

Mulatu Yirga, Information Technology, Wollo University. 

