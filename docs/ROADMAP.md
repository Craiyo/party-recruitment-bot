# Development roadmap

## Phase 0 — Foundation
- [x] Python package scaffold
- [x] Configuration and environment template
- [x] Database integration foundation
- [x] Requirements baseline and open decisions
- [ ] Add CI and PostgreSQL test service

## Phase 1 — Core persistence and recruitment
- [ ] SQLAlchemy models and Alembic migrations
- [ ] Party creation and unique IDs
- [ ] Dynamic role CRUD and ordering
- [ ] Recruitment embed renderer
- [ ] Automatic thread creation
- [ ] Persist and recover message/thread identifiers

## Phase 2 — Signup engine
- [ ] Numbered reply signup
- [ ] Bot mention signup
- [ ] Unregister flow
- [ ] Capacity, duplicate, closed-party validation
- [ ] Signup confirmations and event history

## Phase 3 — Management
- [ ] Header/footer editing
- [ ] Role editing and occupied-role confirmation
- [ ] Player add/remove/replace/move
- [ ] Status controls and permission checks
- [ ] In-place message synchronization

## Phase 4 — Statistics
- [ ] Recruitment creation metrics
- [ ] Signup and departure metrics
- [ ] Date-range filters and timezone presentation
- [ ] Admin/role-based statistics permissions

## Phase 5 — Hardening
- [ ] Automated unit/integration tests
- [ ] Restart and recovery tests
- [ ] Permission and concurrency tests
- [ ] Documentation and deployment guide
