# free-agent-runner

Runs an open-source coding agent (Cline CLI) on Google's free-tier Gemini API, headless, inside
GitHub Actions. Nothing here costs money: Cline is Apache-2.0, the model comes from AI Studio's
free tier, and no payment card is involved at any step.

## What this is for

Free-tier limits are the real constraint on our work, so this repo is both a place to run the agent
and a place to measure it.

- `quota.py` reads Cline session files and prints tokens per model plus a total:
  `python3 quota.py --dir ~/.cline/data/sessions`
- `tests/` covers it: `python3 -m unittest discover -s tests`

## Running the agent

In Actions: **free-agent → Run workflow**. Give it a task and a model. The workflow installs the
CLI, points it at the repository secret `GEMINI_API_KEY`, runs it, prints the diff into the log and
uploads it as the `agent-diff` artifact.

Locally:

```sh
GEMINI_API_KEY=... ./setup-free-agent.sh
CLINE_TRUST_WORKSPACE=1 cline --yolo -c /path/to/scratch-clone "your task"
```

## Scratch checkouts only

The agent runs with `--yolo`, which auto-approves the shell commands it wants to run in its working
directory, and it leaves scratch files behind while it works. It never runs against a live working
copy: every run gets a disposable checkout, and its output is reviewed before anything is committed.

## The honest cost of free

The free model works, and it leaks its reasoning into the code it writes. The first real task it did
here left comments like "Wait, let's look at how sessions are structured..." in the middle of a
function, next to the actual logic. So every diff it produces gets reviewed and cleaned before it
lands. That review step is the price of the free tier, not a bug to wait out.

## Limits we live with

- Gemini 3.x Flash on the free tier: 5 requests per minute, 20 requests per day.
- Gemini 3.1 Flash Lite: 15 requests per minute, 500 requests per day.
- One small task burns dozens of requests, so budget a few small tasks a day, not a daily driver.
