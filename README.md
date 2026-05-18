# Analyzit + Telegram Bot

Analyzit is a lightweight Python toolkit for quick dataset analysis from both:
- a local CLI
- a Telegram bot

Supports: `csv`, `tsv`, `json`, `xlsx`, `xls`

## Features

- Analyze dataset shape, columns, and summary stats
- Clean nulls and duplicates
- Filter rows with query expressions
- Generate visualizations (`hist`, `bar`, `line`, `scatter`, `box`)
- Export text reports
- Run all major actions from Telegram commands

## Project Structure

- `Analyzit/` - core toolkit modules
- `telegram_bot.py` - Telegram bot entrypoint
- `dataset.csv` - sample dataset

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install pandas matplotlib openpyxl python-telegram-bot python-dotenv
```

## CLI Usage

Run with Python module mode:

```bash
python -m Analyzit analyze dataset.csv
python -m Analyzit clean dataset.csv cleaned.csv
python -m Analyzit filter dataset.csv filtered.csv --query "age > 30"
python -m Analyzit visualize dataset.csv --plot hist --x age --output age_hist.png
python -m Analyzit report dataset.csv report.txt
```

## Telegram Bot Setup

1. Create your bot with **@BotFather** and copy the token.
2. Add token to `.env`:

```env
BOT_TOKEN=your_telegram_bot_token
```

3. Start bot:

```bash
python telegram_bot.py
```

## Telegram Commands

- `/start` - show help
- `/analyze` - analyze uploaded dataset
- `/clean` - clean current dataset
- `/filter <query>` - filter rows (example: `/filter age > 30`)
- `/visualize <type> <x> [y]` - create chart
- `/report` - generate report file

Typical flow:
1. Upload a dataset file to bot chat.
2. Run one of the commands above.
3. Bot returns analysis/result files.

## Notes

- The bot stores each user’s latest uploaded file in session memory.
- If bot token is exposed, revoke and regenerate it in BotFather.
