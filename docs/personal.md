# Persistent Agent in personal mode

Personal mode runs in your terminal and stores your conversation, goals, and feedback in a local SQLite file. It uses the same memory, dreaming, and heartbeat ideas as the Slack edition and runs independently of Slack and LangSmith. The model drafts and reviews text. The heartbeat leaves a draft in your local inbox for each new goal.

## Start the model

On this Windows setup, the launcher reads models from `D:\Local-AI-Models\Personal-Agent`. It defaults to Qwen3 4B Instruct with six layers on the laptop GPU. Start it from the repository directory in PowerShell and keep the server terminal open while you use the assistant.

```powershell
pwsh -NoProfile -File scripts/start-personal-model.ps1
```

| Model | File size | Measured chat speed | Use |
| --- | ---: | ---: | --- |
| Qwen3 4B Instruct 2507 | 2.50 GB | 17 tokens/s with six GPU layers, 14 on CPU | Default for chat, goals, and learning |
| Gemma 4 E2B Instruct | 3.11 GB | 32 tokens/s with six GPU layers, 24 on CPU | Fast chat and drafts. It missed the approved lesson in the multi-turn test |
| Liquid LFM2.5 1.2B Instruct | 0.73 GB | 50 tokens/s on CPU | Quick replies. It missed the wording of the sample correction |

These figures come from one short chat prompt per configuration at an 8K context on the i5-12500H and 4 GB RTX 3050 Laptop GPU. Both Gemma and Qwen applied the sample lesson in a direct comparison. Qwen also applied it with the preceding conversation included. Longer prompts can take more time.

Use `-Replace` to switch the running personal model. The watcher reconnects on its next check. These examples switch to Gemma, switch to Liquid, or run Qwen entirely on CPU.

```powershell
pwsh -NoProfile -File scripts/start-personal-model.ps1 -Replace -Model Gemma
pwsh -NoProfile -File scripts/start-personal-model.ps1 -Replace -Model Liquid
pwsh -NoProfile -File scripts/start-personal-model.ps1 -Replace -Model Qwen -GpuLayers 0
```

On another machine, start a local model server that supports OpenAI-compatible chat completions and JSON schema output. Pass its loopback URL and model ID with `--url` and `--model`, or set `PERSONAL_AGENT_URL` and `PERSONAL_AGENT_MODEL`. The defaults are `http://127.0.0.1:17853/v1` and `personal`. The Windows script accepts `-ServerPath` and `-ModelPath` for an existing llama.cpp executable and a GGUF file. Set `PERSONAL_AGENT_MODEL_DIR` to use the named models from a different folder.

## Give it a goal and teach it a preference

Use Python 3.11 or later. Inside an existing uv checkout on Windows you can replace `python` with `.venv/Scripts/python.exe`. Run commands from the repository directory.

```powershell
python personal.py ask "Give me a short plan for a personal writing portfolio."
python personal.py feedback 1 "For project plans, give me a first step I can finish in 20 minutes."
python personal.py dream
python personal.py lessons
python personal.py accept 1
python personal.py ask "Help me plan a weekly writing habit."

python personal.py goal "Publish a three-entry writing portfolio."
python personal.py tick
python personal.py inbox
```

Use the ID printed by `ask` in place of `1`. `lessons` shows corrections awaiting review and their proposed lessons when ready. `dismiss ID` removes an entry from the review queue or from active preferences. `goals` lists open goals, and `done ID` closes one. A reply can receive one correction. Each new chat request includes up to three recent exchanges, eight approved lessons, and five open goals. Full records are stored in `.personal-agent/state.sqlite3`. Use `--state PATH` before a command or set `PERSONAL_AGENT_DB` to try the workflow with a separate database.

## Keep it checking in

Run `python personal.py watch` in a second terminal. It checks every minute by default and works through feedback and goals while the process is running. The Windows model server and watcher can be stopped with Ctrl+C and restarted with their original commands. The watcher retries model errors and resumes from the database after a restart.

The learning loop changes the context sent to the model after you approve a lesson. Model weights are fixed. `watch` handles local drafts and lesson proposals. It stops when its process exits and does not run during sleep.
