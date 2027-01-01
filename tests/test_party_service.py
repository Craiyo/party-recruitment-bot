from uuid import uuid4

import pytest

from party_recruitment_bot.domain.role_parser import RoleDefinition
from party_recruitment_bot.services.party import PartyService


class Transaction:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return False


class FakeSession:
    def __init__(self, scalar_result=None):
        self.scalar_result = scalar_result
        self.added = []
        self.flush_snapshots = []

    def begin(self):
        return Transaction()

    def add(self, instance):
        self.added.append(instance)

    async def scalar(self, statement):
        return self.scalar_result

    async def flush(self):
        self.flush_snapshots.append(tuple(self.added))


@pytest.mark.asyncio
async def test_create_party_persists_party_before_creation_event():
    session = FakeSession()
    service = PartyService(session)

    party = await service.create_party(
        guild_id=10,
        creator_id=20,
        channel_id=30,
        title="Raid recruitment",
        description="Evening raid",
        footer="Bring consumables",
        roles=[
            RoleDefinition("Tank", 1),
            RoleDefinition("Healer", None),
        ],
    )

    assert party.guild_id == 10
    assert party.creator_id == 20
    assert [(role.position, role.name, role.capacity) for role in party.roles] == [
        (1, "Tank", 1),
        (2, "Healer", None),
    ]
    event = session.added[-1]
    assert event.event_type == "party_created"
    assert event.details == {"role_count": 2}

    # The first flush persists the party and its cascaded roles. Only then
    # is the FK-dependent audit event added and flushed.
    assert len(session.flush_snapshots) == 2
    assert session.flush_snapshots[0] == (party,)
    assert session.flush_snapshots[1] == (party, event)


@pytest.mark.asyncio
async def test_attach_discord_message_saves_message_and_thread_ids():
    from party_recruitment_bot.db.models import Party

    party = Party(
        id=uuid4(),
        guild_id=10,
        creator_id=20,
        channel_id=30,
        title="Raid",
        status="recruiting",
    )
    session = FakeSession(scalar_result=party)

    await PartyService(session).attach_discord_message(
        party_id=party.id,
        message_id=40,
        thread_id=50,
    )

    assert party.message_id == 40
    assert party.thread_id == 50
    assert len(session.flush_snapshots) == 1
