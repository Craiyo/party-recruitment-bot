# Requirements baseline

This document records the agreed functional requirements and permission rules.

## Recruitment post

- Custom multi-line header/title, description, and footer; support emojis and Discord mentions.
- Show organizer, unique party ID, recruiting/closed status, and dynamically numbered roles with player names.
- Roles are user-defined and independently configured per party. They can be added, renamed, reordered, and removed, with optional capacity.
- Create an associated thread automatically.
- Keep the original recruitment message synchronized in place; edits must not create a replacement post.

## Signup

- In the party thread, users can reply with the current role number or mention the bot followed by a role number.
- `-` unregisters the user's current signup.
- Validate role numbers, party status, capacity, duplicate signups, and role occupancy.
- A player may hold only one active role per party.
- A player may unregister and then choose another role.
- Server administrators may move a player directly between roles; this is not a new signup event.
- Confirm successful operations and explain invalid, closed, or full-role attempts.

## Permissions

- Party creators can edit party details, role names/order/capacities, and recruiting status.
- Party creators cannot add, remove, replace, move, or otherwise alter another player's signup.
- Regular members can create parties, sign themselves up, and unregister themselves.
- Server administrators can perform all party configuration and player-management actions, including adding, removing, replacing, and moving players.
- Every administrator-initiated player change must record the acting administrator, affected player, action, and timestamp.
- Statistics are admin-only by default, with optional role-based grants.

## Player management and editing

- Administrators can add, remove, replace, move, and correct registered players.
- Renaming or reordering a role preserves registrations.
- Deleting an occupied role requires explicit confirmation.
- All successful edits update the existing recruitment message.

## Persistence and statistics

- Support multiple concurrent parties and persist state across bot restarts.
- Track party creation and successful signup events.
- Preserve signup history and record departures separately.
- Role changes within a party do not count as additional joins.
- Admin-added signups count as joins and identify the acting administrator.
- Provide server-wide and per-player counts for today, yesterday, last 7/30 days, this/previous month, this year, and a custom date range.
- Store timestamps in UTC and display them in the configured server timezone.

## Capacity semantics

- A role's capacity counts active player entries in that role.
- A null capacity means unlimited.
- Capacity must be enforced atomically so concurrent signup attempts cannot overfill a role.

## Persistence model

- PostgreSQL stores party configuration, current signups, and append-only event history.
- A database uniqueness constraint enforces one active role per player per party.
- Historical events remain available if a party is deleted.
- Discord snowflake IDs are stored as 64-bit integers.
