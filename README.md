# Multi-Agent Autonomous Research System

> 4-agent autonomous crew (Researcher, Analyst, Coder, Writer) with stateful LangGraph workflows, human-approval checkpointing, and dynamic error recovery.

Built with **LangGraph** + **Claude Sonnet**. The system kicks off an autonomous research pipeline: the Researcher gathers sources from arXiv and the web, the Analyst scores them for relevance and synthesizes findings, the Coder writes a runnable Python analysis script, and the Writer produces a cited markdown report. Execution pauses at a human-in-the-loop checkpoint before finalization, where you can approve, reject, or request revisions. State is checkpointed to SQLite so runs can resume after interrupts or crashes.

## Demo

```
$ python main.py --task "mixture of experts"
$ crew.kickoff(task="mixture of experts")
> [Researcher] 34 domain sources fetched
> [Analyst] Relevance scored: top 12
> [Coder] analysis_mixture_of_experts_20260416_143022.py ✓
> [Writer] Report: 1,240 words ✓
CHECKPOINT: awaiting human approval ⏳
```

## Architecture

```
         ┌──────────────┐
         │  Researcher  │  arXiv + DuckDuckGo
         └──────┬───────┘
                │ sources
         ┌──────▼───────┐
         │   Analyst    │  LLM relevance scoring + synthesis
         └──────┬───────┘
                │ top_sources + summary
         ┌──────▼───────┐
         │    Coder     │  generates analysis_script.py
         └──────┬───────┘
                │ script_path
         ┌──────▼───────┐
         │   Writer     │  markdown report w/ citations
         └──────┬───────┘
                │ report
         ┌──────▼───────┐
         │   Approval   │  ◀── human-in-loop (interrupt)
         └──┬────────┬──┘
    approved│        │ revise
            ▼        ▼
           END   back to Writer
```

## Features

- **4 specialized agents** with distinct system prompts and responsibilities
- **Stateful workflow** — typed state flows through LangGraph nodes
- **Human-in-the-loop** — execution pauses before finalization via `interrupt_before`
- **Checkpointing** — SQLite-backed resume after crashes (`python main.py --resume --thread-id ...`)
- **Dynamic error recovery** — retry router loops back on transient failures
- **Source hybrid search** — arXiv for papers, DuckDuckGo for broader web context
- **Structured JSON scoring** — robust extraction even when the LLM wraps output

## Setup

```bash
git clone https://github.com/<your-username>/multi-agent-research-system.git
cd multi-agent-research-system

python -m venv .venv
source .venv/bin/activate            # on Windows: .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# edit .env and paste your Anthropic API key
```

Get an API key from [console.anthropic.com](https://console.anthropic.com).

## Usage

Start a new research run:

```bash
python main.py --task "retrieval augmented generation"
```

Resume a checkpointed run:

```bash
python main.py --resume --thread-id run-a1b2c3d4
```

Outputs land in `outputs/`:
- `analysis_<task>_<timestamp>.py` — runnable analysis script
- `report_<task>_<timestamp>.md` — final cited report

## Project Structure

```
multi-agent-research-system/
├── main.py                      # CLI entry point
├── requirements.txt
├── .env.example
├── src/
│   ├── state.py                 # CrewState TypedDict schema
│   ├── graph.py                 # LangGraph wiring
│   ├── checkpointer.py          # SQLite checkpointer
│   ├── human_loop.py            # Approval CLI prompts
│   ├── agents/
│   │   ├── llm.py               # Shared Claude client
│   │   ├── researcher.py
│   │   ├── analyst.py
│   │   ├── coder.py
│   │   └── writer.py
│   └── tools/
│       ├── search.py            # arXiv + DuckDuckGo
│       └── file_writer.py
├── tests/
│   └── test_graph.py
└── outputs/                     # generated scripts + reports
```

## Tests

```bash
pip install pytest
pytest tests/
```

## How It Works — Deep Dive

### State flow
Every node receives the full `CrewState` dict and returns a partial dict. LangGraph merges the returned partial into the global state. The `errors` field uses `Annotated[list, add]` so errors from multiple nodes accumulate instead of overwriting.

### Human-in-loop
The graph is compiled with `interrupt_before=["approval"]`. When `graph.invoke()` reaches the approval node, it returns control to the caller. The CLI displays the report, prompts for approve/reject/revise, calls `graph.update_state()` with the decision, then resumes with `graph.stream(None, config)`. If the user requests revisions, the conditional edge after `approval` routes back to `writer`, which re-runs with the feedback in state.

### Retry & error recovery
The router `_should_retry` after the Researcher checks whether the sources list is empty. If so and `retry_count < MAX_RETRIES`, it routes to a `bump_retry` node (which increments the counter) and back to `researcher`. This pattern generalizes: any node can push to `errors` and the router decides whether to loop.

### Checkpointing
`SqliteSaver` persists state after every node execution, keyed by `thread_id`. If the process dies mid-run, `--resume --thread-id X` picks up from the last successful node.

## Tech Stack

- **LangGraph** — graph orchestration + checkpointing
- **LangChain Anthropic** — Claude Sonnet client
- **arxiv** — paper search
- **duckduckgo-search** — web search
- **Rich** — CLI formatting
- **Pydantic** — (via LangGraph) validation

## License

MIT
