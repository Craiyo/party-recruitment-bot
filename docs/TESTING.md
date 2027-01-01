# Test build guide

This build is an early-access test version of the Discord bot. It is a Python application, not a standalone Windows executable.

## What is included in this test build

- Installable Python wheel and source distribution.
- The initial `/party create` slash command.
- PostgreSQL persistence for parties, roles, signups, and audit events.
- Creation of the recruitment embed and its signup thread.

## Not implemented in this build yet

- Joining or leaving by replying with a role number or `-` in the thread.
- Automatic editing of the original recruitment embed when the roster changes.
- Party edit/close commands, administrator roster-management commands, and statistics.
- Recovery/repair of Discord posts or threads after partial failures.

Do not use this build for a live production recruitment workflow. It is for testing setup, bot connectivity, database migrations, and party creation.

## Requirements

- Python 3.11 or newer.
- A Discord application/bot token.
- A PostgreSQL database. The dedicated Supabase project can be used.
- The bot invited to a test Discord server with the `bot` and `applications.commands` scopes and permissions to send messages, embed links, create public threads, and send messages in threads.

Enable **Message Content Intent** in the Discord Developer Portal. The current build enables it in code for the upcoming reply-signup feature.

## Install from the GitHub Actions artifact

1. Open the repository's **Actions** tab.
2. Open the latest successful **Test build** run for the `feature/database-foundation` branch.
3. Download the `party-recruitment-bot-test-build` artifact and extract it.
4. For source-based installation, download the repository source ZIP from the same artifact or clone the branch.

## Configure and run from source

Clone the feature branch:

```bash
git clone --branch feature/database-foundation https://github.com/Craiyo/party-recruitment-bot.git
cd party-recruitment-bot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
cp .env.example .env
```

Edit `.env` locally. Set:

- `DISCORD_TOKEN` to the bot token.
- `DATABASE_URL` to the dedicated bot database's PostgreSQL connection string, using the `postgresql+asyncpg://` scheme.
- `DEFAULT_TIMEZONE=Asia/Kolkata` if you want India time in future timestamp displays.

Never share or commit the populated `.env` file.

Apply migrations and start the bot:

```bash
alembic upgrade head
party-recruitment-bot
```

## First Discord test

1. Confirm the bot comes online without database or login errors.
2. In the test server, run `/party create`.
3. Try a title such as `Build Test Party`.
4. Supply roles on separate lines, for example:

```text
Tank | 1
Healer | 1
DPS | unlimited
```

5. Confirm that the bot posts a recruitment embed and creates a thread attached to that post.
6. Confirm the party appears in the database and that the party record contains the Discord message and thread IDs.

At this stage, posting `1` or `-` in the thread will **not** register or unregister a player; that listener is the next implementation milestone.

## Run local checks

```bash
ruff check .
pytest
```

If startup fails, capture the terminal traceback with secrets removed. Never paste your bot token or database password into an issue or chat.
