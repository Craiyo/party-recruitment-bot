# Development roadmap

## Phase 0 — Foundation
- [x] Python package scaffold and environment configuration
- [x] Supabase PostgreSQL connection verified
- [x] Initial database schema applied to the development Supabase project
- [x] Requirements and permission rules clarified
- [ ] Add CI PostgreSQL integration service

## Phase 1 — Core persistence and recruitment
- [x] SQLAlchemy models for parties, roles, signups, and event history
- [x] Initial Alembic migration
- [ ] Party creation service and unique party IDs
- [ ] Dynamic role CRUD and safe reordering
- [ ] Recruitment embed renderer
- [ ] Automatic thread creation
- [ ] Persist and recover message/thread identifiers

## Phase 2 — Signup engine
- [ ] Numbered reply signup
- [ ] Bot mention signup
- [ ] Unregister flow
- [ ] Atomic capacity and duplicate validation
- [ ] Closed-party validation
- [ ] Signup confirmations and event history

## Phase 3 — Management
- [ ] Creator-only party configuration commands
- [ ] Admin-only player add/remove/replace/move commands
- [ ] Occupied-role deletion confirmation
- [ ] Status controls and permission checks
- [ ] In-place recruitment message synchronization

## Phase 4 — Statistics
- [ ] Recruitment creation metrics
- [ ] Signup and departure metrics
- [ ] Date-range filters and timezone presentation
- [ ] Admin/role-based statistics permissions

## Phase 5 — Hardening and release
- [ ] Unit and PostgreSQL integration tests
- [ ] Restart and recovery tests
- [ ] Permission and concurrency tests
- [ ] Deployment and administrator documentation
