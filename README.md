# Gen AI PM Assistant — Local Setup (PyCharm + Ollama + Llama 3.3)

A command-line tool that uses a **locally-running Llama 3.3 model** (via Ollama) to help you generate:
1. Meeting minutes from raw notes
2. Executive status report summaries
3. Risk registers
4. Stakeholder-specific message rewrites
5. Retrospective theme synthesis

Everything runs on your laptop — no API key, no internet required once set up, no per-use cost.

## Setup Steps

### 1. Install Ollama
Download and install from https://ollama.com/download (Windows, Mac, and Linux supported).
Once installed, Ollama runs as a background service — you can confirm it's running by opening a terminal and typing:
```bash
ollama --version
```

### 2. Pull the Llama 3.3 model
In any terminal (not PyCharm needed for this step):
```bash
ollama pull llama3.3
```

**Important sizing note:** Llama 3.3 is a 70B-parameter model — the download is roughly 40GB, and it runs best with 48GB+ of RAM (or a good GPU). If your laptop is more modest, swap to the smaller Llama 3.1 8B model instead:
```bash
ollama pull llama3.1
```
Then in `pm_assistant.py`, change:
```python
MODEL = "llama3.3"
```
to:
```python
MODEL = "llama3.1"
```

### 3. Open the project in PyCharm
Create a new PyCharm project (or open this folder), and copy in:
- `pm_assistant.py`
- `requirements.txt`

### 4. Install the Python dependency
Open the PyCharm terminal (bottom toolbar → Terminal) and run:
```bash
pip install -r requirements.txt
```

### 5. Make sure Ollama is running
Ollama usually starts automatically after install. If not, run:
```bash
ollama serve
```
in a terminal (leave it running in the background), or just open the Ollama desktop app.

### 6. Run the tool
Right-click `pm_assistant.py` in PyCharm → **Run**, or in the terminal:
```bash
python pm_assistant.py
```

The script checks that Ollama is running and that the model is pulled before showing the menu. Pick a task, paste in your raw notes/data when prompted, and type `END` on its own line when you're done pasting. Output prints to screen and you can optionally save it to a file.

## Notes
- **No API key needed** — this is fully local. Nothing is sent over the internet.
- First response after starting the tool may be slow (a minute or more) while Ollama loads the model into memory. Subsequent responses in the same session are faster.
- Response quality from Llama 3.3 is strong but will differ somewhat from Claude — you may want to tweak the `system_prompt` text in each function in `pm_assistant.py` to steer style/format if outputs aren't quite what you want.
- To see all models you've pulled: `ollama list`. To remove one and free disk space: `ollama rm <model-name>`.

## Extending It
Want to add more tools? Follow the pattern of any existing function (e.g., `generate_meeting_minutes`) — write a system prompt, capture input, call `call_llm()`, and add it to the `menu` dictionary in `main()`.
