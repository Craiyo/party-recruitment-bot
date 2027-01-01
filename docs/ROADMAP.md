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
- [x] Party/role/signup persistence constraints and indexes
- [x] Party creation service and UUID party IDs
- [ ] Dynamic role CRUD and safe reordering
- [x] Initial recruitment embed renderer
- [x] Automatic signup thread creation
- [x] Persist Discord message/thread identifiers\n- [ ] Restart recovery and missing-thread repair

## Phase 2 — Signup engine
- [x] Transactional self-signup and unregister service methods
- [x] Administrator add/remove/move/replace/correct service methods
- [x] Closed-party, invalid-role, duplicate-signup, and capacity validation in the service layer
- [x] Signup and departure audit-event creation
- [ ] Numbered reply signup handler
- [ ] Bot mention signup handler
- [ ] Connect service methods to Discord thread messages
- [ ] PostgreSQL concurrency/integration tests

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
