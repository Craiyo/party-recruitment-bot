# Requirements baseline

This document captures the supplied project requirements.

## Recruitment post
- Custom multi-line header/title, description, and footer; support emojis and Discord mentions.
- Show organizer, unique party ID, status, and dynamic numbered roles with player names.
- Roles are user-defined, independently configured per party, reorderable, renameable, removable, and optionally capacity-limited.
- Create an associated thread automatically; keep the original recruitment message synchronized in place.

## Signup
- In the party thread, users can reply with a current role number or mention the bot followed by a role number.
- `-` unregisters the user's previous signup.
- Validate role numbers, closed status, capacity, duplicate signups, and role occupancy rules.
- Confirm successful operations and report invalid/full-role attempts.

## Status and permissions
- Status values: recruiting and closed.
- Party creator and server administrators can change status and manage the party.
- Regular members can create parties and sign up.
- Role editing and player management are restricted to the creator/admin according to the supplied permission matrix.
- The later editing section specifically says only the original creator can edit; this conflicts with the earlier creator/admin matrix and must be clarified before implementation.

## Player management and editing
- Add, remove, replace, move, and correct registered players.
- Edit header, description, footer, roles, order, and capacities after creation.
- Deleting an occupied role requires confirmation.
- Renaming/reordering a role must preserve its registrations.
- Save changes and update the existing original message; do not create a replacement post.

## Persistence and statistics
- Support multiple concurrent parties and persist all state across restarts.
- Track successful party creation events and successful signup events.
- Preserve signup history and record departures separately.
- Role changes within a party are not additional joins.
- Admin-added signups count as joins and identify the actor.
- Support server-wide and per-player counts, with date ranges: today, yesterday, last 7/30 days, this/previous month, this year, and custom range.
- Store timestamps in UTC; display in a configured server timezone.
- Statistics access is admin-only by default, with optional role-based grants.

## Open decisions
- Resolve the editing permission conflict described above.
- Define whether one player may occupy multiple roles in the same party (recommended: one active role per player per party).
- Define whether role capacity counts users, slots, or named roster entries.
- Confirm the reference screenshot/design details when available.
