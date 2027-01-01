from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import Party, PartyEvent, PartyRole, PartySignup
from ..domain.enums import RecruitmentStatus, SignupSource
from ..domain.errors import (
    AlreadySignedUp,
    NotSignedUp,
    PartyClosed,
    PartyNotFound,
    RoleFull,
    RoleNotFound,
)


class SignupService:
    """Transactional signup operations.

    Each public method owns its transaction and expects a fresh AsyncSession.
    Locking the party row serializes roster changes within one party, so role
    capacity checks cannot race with another signup or move operation.
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def register(
        self,
        *,
        party_id: UUID,
        role_number: int,
        player_id: int,
        player_name: str,
    ) -> PartySignup:
        async with self.session.begin():
            party = await self._locked_party(party_id)
            if party.status != RecruitmentStatus.RECRUITING:
                raise PartyClosed("This party is no longer accepting signups.")

            role = await self._role_at_position(party_id, role_number)
            existing = await self._signup_for_player(party_id, player_id)
            if existing is not None:
                if existing.role_id == role.id:
                    raise AlreadySignedUp("You are already signed up for this role.")
                raise AlreadySignedUp(
                    "You already occupy another role. Send '-' before choosing a new role."
                )
            await self._ensure_role_has_space(role)

            signup = PartySignup(
                id=uuid4(),
                party_id=party_id,
                role_id=role.id,
                player_id=player_id,
                player_name=player_name,
                source=SignupSource.SELF_SERVICE,
            )
            self.session.add(signup)
            self._add_event(
                party,
                "signup_joined",
                player_id=player_id,
                actor_id=player_id,
                role_id=role.id,
                details={"source": SignupSource.SELF_SERVICE},
            )
            await self.session.flush()
            return signup

    async def unregister(self, *, party_id: UUID, player_id: int) -> None:
        async with self.session.begin():
            party = await self._locked_party(party_id)
            signup = await self._signup_for_player(party_id, player_id)
            if signup is None:
                raise NotSignedUp("You do not have an active signup in this party.")

            role_id = signup.role_id
            self._add_event(
                party,
                "signup_left",
                player_id=player_id,
                actor_id=player_id,
                role_id=role_id,
                details={"source": signup.source},
            )
            await self.session.delete(signup)

    async def admin_add(
        self,
        *,
        party_id: UUID,
        role_number: int,
        player_id: int,
        player_name: str,
        actor_id: int,
    ) -> PartySignup:
        async with self.session.begin():
            party = await self._locked_party(party_id)
            role = await self._role_at_position(party_id, role_number)
            existing = await self._signup_for_player(party_id, player_id)
            if existing is not None:
                raise AlreadySignedUp("That player already occupies a role in this party.")
            await self._ensure_role_has_space(role)

            signup = PartySignup(
                id=uuid4(),
                party_id=party_id,
                role_id=role.id,
                player_id=player_id,
                player_name=player_name,
                source=SignupSource.ADMIN,
                added_by=actor_id,
            )
            self.session.add(signup)
            self._add_event(
                party,
                "signup_joined",
                player_id=player_id,
                actor_id=actor_id,
                role_id=role.id,
                details={"source": SignupSource.ADMIN},
            )
            await self.session.flush()
            return signup

    async def admin_remove(
        self, *, party_id: UUID, player_id: int, actor_id: int
    ) -> None:
        async with self.session.begin():
            party = await self._locked_party(party_id)
            signup = await self._signup_for_player(party_id, player_id)
            if signup is None:
                raise NotSignedUp("That player has no active signup in this party.")

            self._add_event(
                party,
                "signup_removed_admin",
                player_id=player_id,
                actor_id=actor_id,
                role_id=signup.role_id,
                details={"previous_source": signup.source},
            )
            await self.session.delete(signup)

    async def admin_move(
        self,
        *,
        party_id: UUID,
        player_id: int,
        target_role_number: int,
        actor_id: int,
        player_name: str | None = None,
    ) -> PartySignup:
        async with self.session.begin():
            party = await self._locked_party(party_id)
            target_role = await self._role_at_position(party_id, target_role_number)
            signup = await self._signup_for_player(party_id, player_id)
            if signup is None:
                raise NotSignedUp("That player has no active signup in this party.")
            if signup.role_id == target_role.id:
                raise AlreadySignedUp("That player is already in the selected role.")

            await self._ensure_role_has_space(target_role)
            previous_role_id = signup.role_id
            signup.role_id = target_role.id
            if player_name is not None:
                signup.player_name = player_name
            self._add_event(
                party,
                "signup_moved",
                player_id=player_id,
                actor_id=actor_id,
                role_id=target_role.id,
                details={"from_role_id": str(previous_role_id), "to_role_id": str(target_role.id)},
            )
            await self.session.flush()
            return signup


    async def admin_replace(
        self,
        *,
        party_id: UUID,
        old_player_id: int,
        new_player_id: int,
        new_player_name: str,
        actor_id: int,
    ) -> PartySignup:
        """Replace a roster member; the replacement is recorded as a new join."""
        async with self.session.begin():
            party = await self._locked_party(party_id)
            signup = await self._signup_for_player(party_id, old_player_id)
            if signup is None:
                raise NotSignedUp("The player being replaced has no active signup.")

            if old_player_id != new_player_id:
                replacement = await self._signup_for_player(party_id, new_player_id)
                if replacement is not None:
                    raise AlreadySignedUp(
                        "The replacement player already occupies a role in this party."
                    )
                self._add_event(
                    party,
                    "signup_removed_admin",
                    player_id=old_player_id,
                    actor_id=actor_id,
                    role_id=signup.role_id,
                    details={"reason": "replaced"},
                )
                self._add_event(
                    party,
                    "signup_joined",
                    player_id=new_player_id,
                    actor_id=actor_id,
                    role_id=signup.role_id,
                    details={"source": SignupSource.ADMIN, "replaced_player_id": old_player_id},
                )
                signup.source = SignupSource.ADMIN
                signup.added_by = actor_id
            elif signup.player_name != new_player_name:
                self._add_event(
                    party,
                    "signup_corrected",
                    player_id=old_player_id,
                    actor_id=actor_id,
                    role_id=signup.role_id,
                    details={
                        "previous_name": signup.player_name,
                        "new_name": new_player_name,
                    },
                )

            signup.player_id = new_player_id
            signup.player_name = new_player_name
            await self.session.flush()
            return signup

    async def _locked_party(self, party_id: UUID) -> Party:
        party = await self.session.scalar(
            select(Party).where(Party.id == party_id).with_for_update()
        )
        if party is None:
            raise PartyNotFound("Party not found.")
        return party

    async def _role_at_position(self, party_id: UUID, position: int) -> PartyRole:
        if position < 1:
            raise RoleNotFound("Role numbers start at 1.")
        role = await self.session.scalar(
            select(PartyRole).where(
                PartyRole.party_id == party_id,
                PartyRole.position == position,
            )
        )
        if role is None:
            raise RoleNotFound(f"Role {position} does not exist.")
        return role

    async def _signup_for_player(self, party_id: UUID, player_id: int) -> PartySignup | None:
        return await self.session.scalar(
            select(PartySignup).where(
                PartySignup.party_id == party_id,
                PartySignup.player_id == player_id,
            )
        )

    async def _ensure_role_has_space(self, role: PartyRole) -> None:
        if role.capacity is None:
            return
        occupied = await self.session.scalar(
            select(func.count())
            .select_from(PartySignup)
            .where(PartySignup.role_id == role.id)
        )
        if occupied >= role.capacity:
            raise RoleFull(f"Role '{role.name}' is full.")

    def _add_event(
        self,
        party: Party,
        event_type: str,
        *,
        player_id: int,
        actor_id: int,
        role_id: UUID,
        details: dict,
    ) -> None:
        self.session.add(
            PartyEvent(
                id=uuid4(),
                party_id=party.id,
                guild_id=party.guild_id,
                event_type=event_type,
                player_id=player_id,
                actor_id=actor_id,
                role_id=role_id,
                details=details,
            )
        )
