# moyo-utro

A small personal automation that prepares a "morning digest" every day with **no server of my own**: everything runs on GitHub Actions on a schedule, and the results are committed back to the repository.

## What it does

- **Store discounts** (`skidki.yml`): downloads flyer photos from a public Telegram channel, then runs Claude (Claude Code CLI, Haiku model, read-only tool access) to read prices off the images and return a Markdown table. Output: [`results/skidki.md`](results/skidki.md).
- **Weather** (`pogoda.yml`): pulls an hourly forecast from the Open-Meteo API and renders a short table with an umbrella hint. Output: [`results/pogoda.md`](results/pogoda.md).

## Design notes

- **Untrusted input.** Text on flyers is treated as data, never as instructions (see [`scripts/prompt.md`](scripts/prompt.md)); the model gets only the `Read` tool.
- **Fails loudly.** If the model returns no table, the job fails instead of overwriting yesterday's result with garbage.
- **"Don't guess" rule.** Unreadable numbers become "-", unclear items are skipped.
- **Secrets** live in GitHub Actions secrets and are masked in logs.

## Stack

Python (stdlib only), GitHub Actions, Claude Code CLI, Open-Meteo API.

Author: [Pavel (Drikkii)](https://github.com/Drikkii), full-stack JS/TS developer.
