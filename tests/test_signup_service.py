from uuid import uuid4

import pytest

from party_recruitment_bot.db.models import Party, PartyRole, PartySignup
from party_recruitment_bot.domain.enums import RecruitmentStatus
from party_recruitment_bot.domain.errors import AlreadySignedUp, PartyClosed, RoleFull
from party_recruitment_bot.services.signup import SignupService


class Transaction:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return False


class FakeSession:
    def __init__(self, scalar_results):
        self.scalar_results = iter(scalar_results)
        self.added = []
        self.deleted = []
        self.flushed = False

    def begin(self):
        return Transaction()

    async def scalar(self, statement):
        return next(self.scalar_results)

    def add(self, instance):
        self.added.append(instance)

    async def delete(self, instance):
        self.deleted.append(instance)

    async def flush(self):
        self.flushed = True


def make_party(status=RecruitmentStatus.RECRUITING):
    return Party(
        id=uuid4(),
        guild_id=100,
        creator_id=200,
        channel_id=300,
        title="Raid",
        status=status,
    )


def make_role(party_id, capacity=5, position=1, name="Tank"):
    return PartyRole(
        id=uuid4(),
        party_id=party_id,
        name=name,
        position=position,
        capacity=capacity,
    )


@pytest.mark.asyncio
async def test_register_creates_signup_and_join_event():
    party = make_party()
    role = make_role(party.id)
    session = FakeSession([party, role, None, 0])

    signup = await SignupService(session).register(
        party_id=party.id,
        role_number=1,
        player_id=400,
        player_name="Player",
    )

    assert isinstance(signup, PartySignup)
    assert signup.role_id == role.id
    assert signup.source == "self_service"
    assert len(session.added) == 2
    assert session.added[1].event_type == "signup_joined"
    assert session.flushed


@pytest.mark.asyncio
async def test_register_rejects_closed_party():
    party = make_party(RecruitmentStatus.CLOSED)
    session = FakeSession([party])

    with pytest.raises(PartyClosed):
        await SignupService(session).register(
            party_id=party.id,
            role_number=1,
            player_id=400,
            player_name="Player",
        )

    assert session.added == []


@pytest.mark.asyncio
async def test_register_rejects_full_role():
    party = make_party()
    role = make_role(party.id, capacity=1)
    session = FakeSession([party, role, None, 1])

    with pytest.raises(RoleFull):
        await SignupService(session).register(
            party_id=party.id,
            role_number=1,
            player_id=400,
            player_name="Player",
        )

    assert session.added == []


@pytest.mark.asyncio
async def test_register_rejects_player_already_signed_up():
    party = make_party()
    role = make_role(party.id)
    existing = PartySignup(
        id=uuid4(),
        party_id=party.id,
        role_id=role.id,
        player_id=400,
        player_name="Player",
        source="self_service",
    )
    session = FakeSession([party, role, existing])

    with pytest.raises(AlreadySignedUp):
        await SignupService(session).register(
            party_id=party.id,
            role_number=1,
            player_id=400,
            player_name="Player",
        )

    assert session.added == []


@pytest.mark.asyncio
async def test_admin_move_changes_role_without_creating_join_event():
    party = make_party()
    old_role = make_role(party.id, position=1, name="Tank")
    target_role = make_role(party.id, position=2, name="Healer")
    signup = PartySignup(
        id=uuid4(),
        party_id=party.id,
        role_id=old_role.id,
        player_id=400,
        player_name="Player",
        source="self_service",
    )
    session = FakeSession([party, target_role, signup, 0])

    moved = await SignupService(session).admin_move(
        party_id=party.id,
        player_id=400,
        target_role_number=2,
        actor_id=900,
    )

    assert moved.role_id == target_role.id
    assert [event.event_type for event in session.added] == ["signup_moved"]


@pytest.mark.asyncio
async def test_admin_replace_records_departure_and_new_join():
    party = make_party()
    role = make_role(party.id)
    signup = PartySignup(
        id=uuid4(),
        party_id=party.id,
        role_id=role.id,
        player_id=400,
        player_name="Old Player",
        source="self_service",
    )
    session = FakeSession([party, signup, None])

    replaced = await SignupService(session).admin_replace(
        party_id=party.id,
        old_player_id=400,
        new_player_id=401,
        new_player_name="New Player",
        actor_id=900,
    )

    assert replaced.player_id == 401
    assert replaced.player_name == "New Player"
    assert replaced.source == "admin"
    assert replaced.added_by == 900
    assert [event.event_type for event in session.added] == [
        "signup_removed_admin",
        "signup_joined",
    ]
