# Party Recruitment Bot

A configurable Discord party recruitment bot with dynamic role signups, automatic threads, persistent party management, and recruitment statistics.

## Planned capabilities

- Custom recruitment headers, descriptions, footers, and role lists
- Per-party role configuration with optional capacity limits
- Automatic thread creation for each recruitment post
- Numbered role signup and `-` unregister flow
- Recruiting/closed status with creator/admin permissions
- Organizer/admin tools for editing roles and registrations
- Persistent data and historical activity statistics
- UTC event timestamps with configurable display timezone

## Requirements

- Python 3.11+
- PostgreSQL 15+
- A Discord application and bot token

## Quick start

1. Create a PostgreSQL database.
2. Copy `.env.example` to `.env` and configure it.
3. Install the project:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
   pip install -e ".[dev]"
   ```

4. Invite the bot with the required application-command and thread/message permissions.
5. Start the bot:

   ```bash
   party-recruitment-bot
   ```

## Configuration

See `.env.example`. Never commit `.env` or expose your bot token.

## Development

```bash
pytest
ruff check .
ruff format --check .
```

## Project status

Initial scaffold. Features will be implemented incrementally; see `docs/ROADMAP.md`.

## License

MIT. See `LICENSE`.
