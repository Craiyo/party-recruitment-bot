from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base

if TYPE_CHECKING:
    from .party import Party
    from .role import PartyRole


class PartySignup(Base):
    """Current roster; one active role per player in a party."""

    __tablename__ = "party_signups"
    __table_args__ = (
        UniqueConstraint("party_id", "player_id", name="uq_party_signups_party_player"),
        CheckConstraint("source IN ('self_service', 'admin')", name="ck_party_signups_source"),
        ForeignKeyConstraint(
            ["role_id", "party_id"],
            ["party_roles.id", "party_roles.party_id"],
            ondelete="CASCADE",
            name="fk_party_signups_role_party",
        ),
        Index("ix_party_signups_role_party", "role_id", "party_id"),
    )

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    party_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="CASCADE"), nullable=False
    )
    role_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    player_name: Mapped[str] = mapped_column(String(100), nullable=False)
    source: Mapped[str] = mapped_column(String(20), nullable=False, default="self_service")
    added_by: Mapped[int | None] = mapped_column(BigInteger)
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    party: Mapped["Party"] = relationship(back_populates="signups")
    role: Mapped["PartyRole"] = relationship(back_populates="signups", foreign_keys=[role_id])
