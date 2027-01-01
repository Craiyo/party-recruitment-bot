from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import Party, PartyEvent, PartyRole
from ..domain.enums import RecruitmentStatus
from ..domain.role_parser import RoleDefinition


class PartyService:
    """Persistence operations for party creation and Discord message linkage."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_party(
        self,
        *,
        guild_id: int,
        creator_id: int,
        channel_id: int,
        title: str,
        description: str,
        footer: str,
        roles: list[RoleDefinition],
    ) -> Party:
        async with self.session.begin():
            party_id = uuid4()
            role_models = [
                PartyRole(
                    id=uuid4(),
                    party_id=party_id,
                    name=role_definition.name,
                    position=position,
                    capacity=role_definition.capacity,
                )
                for position, role_definition in enumerate(roles, start=1)
            ]
            party = Party(
                id=party_id,
                guild_id=guild_id,
                creator_id=creator_id,
                channel_id=channel_id,
                title=title,
                description=description,
                footer=footer,
                status=RecruitmentStatus.RECRUITING,
                roles=role_models,
            )
            self.session.add(party)

            # PartyEvent has a database FK to Party but no ORM relationship.
            # Flush the party (and its cascaded roles) before inserting the event.
            await self.session.flush()

            self.session.add(
                PartyEvent(
                    id=uuid4(),
                    party_id=party.id,
                    guild_id=guild_id,
                    event_type="party_created",
                    player_id=creator_id,
                    actor_id=creator_id,
                    details={"role_count": len(roles)},
                )
            )
            await self.session.flush()
            return party

    async def attach_discord_message(
        self,
        *,
        party_id: UUID,
        message_id: int,
        thread_id: int | None,
    ) -> None:
        async with self.session.begin():
            party = await self.session.scalar(
                select(Party).where(Party.id == party_id).with_for_update()
            )
            if party is None:
                raise ValueError("Party disappeared before Discord message linkage.")
            party.message_id = message_id
            party.thread_id = thread_id
            await self.session.flush()
