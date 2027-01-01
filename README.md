# Party Recruitment Bot

A configurable Discord bot for creating party-recruitment posts, managing role signups, and recording recruitment activity.

> **Development status:** PostgreSQL persistence and the transactional signup service layer are implemented. Discord commands, message/thread integration, and end-to-end behavior are still under development. This is not yet production-ready.

## Implemented foundation

- SQLAlchemy models for parties, configurable roles, active signups, and append-only party events.
- Alembic migrations for the PostgreSQL schema.
- Transactional signup service operations for self-signup, unregistering, and administrator add/remove/move/replace/correct actions.
- Party-row locking to serialize signup changes and prevent capacity races between bot operations.
- Database uniqueness constraint enforcing one active role per player per party.
- Audit events recording signup, departure, and administrator changes.

## Planned Discord features

- Custom recruitment header/title, description, footer, emojis, and mentions.
- Numbered dynamic roles with player names and optional capacity.
- Automatic discussion thread for each recruitment post.
- Numbered role signup and `-` unregister replies in the party thread.
- Live synchronization of the original recruitment post.
- Statistics with date filters and configurable display timezone.

## Permission model

| Action | Party creator | Regular member | Server administrator |
|---|---:|---:|---:|
| Edit party text and role configuration | Yes | No | Yes |
| Reorder, rename, add, or remove roles | Yes | No | Yes |
| Change role capacity | Yes | No | Yes |
| Close or reopen recruitment | Yes | No | Yes |
| Sign up or unregister themselves | Yes | Yes | Yes |
| Add, remove, replace, or move another player | No | No | Yes |

Every administrator-initiated player change is recorded with the acting administrator and affected player. Moving a player between roles does not count as a new signup. Removing an occupied role requires confirmation.

## Technology

- Python 3.11+
- discord.py 2.x
- PostgreSQL 15+
- SQLAlchemy 2.x (async)
- asyncpg
- Alembic
- pytest and Ruff

Supabase can host the PostgreSQL database. The bot connects using its PostgreSQL connection string; it does not require the Supabase public API.

## Setup

### 1. Clone and install

```bash
git clone https://github.com/Craiyo/party-recruitment-bot.git
cd party-recruitment-bot

python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

### 2. Configure environment

Copy `.env.example` to `.env` and set:

- `DISCORD_TOKEN`: the bot token from the Discord Developer Portal.
- `DATABASE_URL`: PostgreSQL URL using the `postgresql+asyncpg://` driver.
- `DEFAULT_TIMEZONE`: timezone used when displaying event timestamps (for example, `Asia/Kolkata`).
- `LOG_LEVEL`: application log level.

Keep `.env` private. Never commit tokens, passwords, or connection strings.

### 3. Apply database migrations

```bash
alembic upgrade head
```

### 4. Run checks

```bash
ruff check .
pytest
```

### 5. Start the bot

```bash
party-recruitment-bot
```

The Discord application must have the message content intent enabled for the planned thread-reply signup flow. Invite it with the bot and application-command scopes and the message/thread permissions needed by the features you enable.

## Project structure

```text
src/party_recruitment_bot/
  cogs/       Discord command and event handlers
  db/         SQLAlchemy models and session setup
  domain/     Domain enums and errors
  services/   Transactional recruitment operations
migrations/   Alembic migration environment and revisions
docs/         Requirements and development roadmap
tests/        Automated tests
```

## Documentation

- [Requirements](docs/REQUIREMENTS.md)
- [Development roadmap](docs/ROADMAP.md)

## License

MIT. See [LICENSE](LICENSE).
