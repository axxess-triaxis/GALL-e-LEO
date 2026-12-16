# AGENTS.md

Guidance for AI coding agents (Claude Code, Codex, Copilot, Cursor and others) working in this repository.

## Purpose

Triaxis Ventures' entry to GOSIM's Agent Observer hackathon. The starter kit (`challenge/`, runners, scorer) is upstream and used as-is; Triaxis' own work is the strategy experiments.

## Repository map

- `agent/`: the submitted agent; `my_strategy.py` is the file you edit and submit
- `agent_baseline/`, `agent_full/`, `agent_ref/`, `agent_unified/`: strategy variants compared in experiments
- `challenge/`, `scenarios/`: upstream challenge definition and scenarios
- `local_runner.py`, `score_decisions.py`, `pack_agent.py`: upstream local runner, scorer and packager
- `scripts/seed_sweep.py`: seed sweeps; results in `scripts/seed_sweep_results.json`
- `docs/EXPERIMENTS.md`, `docs/results/`: experiment log and score reports

## Commands

```bash
bash run_baseline.sh    # .bat on Windows, .command on macOS; the .sh files are not executable in git
bash run_demo_week.sh   # quick end-to-end look
pip install -r agent/requirements.txt
```

## CI

`ci.yml` runs `tests/` (strategy unit tests and a demo-week run of each agent) on every pull request and on `master`; CodeQL also runs. Validate a strategy by running the local runner on a public scenario; it reproduces the platform's `score_report.json`.

## Rules

- Do not modify upstream starter-kit files (`challenge/`, runners, scorer); change only `agent*/` strategies, `tests/`, `scripts/` and `docs/`.
- Record every strategy change and its score in `docs/EXPERIMENTS.md`.
- The competition window has closed; treat this repo as an archive unless told otherwise.
- Never commit secrets, tokens or `.env` files; document new variables by name only.
- Keep changes small and focused; match the style of the surrounding code.

## Further reading

- `QUICKSTART.md` (and `QUICKSTART_ZH.md`)
- `README.md`: detailed engineering guide
- `docs/EXPERIMENTS.md`
