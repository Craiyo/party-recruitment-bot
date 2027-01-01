from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base

if TYPE_CHECKING:
    from .party import Party
    from .signup import PartySignup


class PartyRole(Base):
    __tablename__ = "party_roles"
    __table_args__ = (
        UniqueConstraint("party_id", "position", name="uq_party_roles_party_position"),
        UniqueConstraint("party_id", "name", name="uq_party_roles_party_name"),
        UniqueConstraint("id", "party_id", name="uq_party_roles_id_party"),
        CheckConstraint("position >= 1", name="ck_party_roles_position_positive"),
        CheckConstraint(
            "capacity IS NULL OR capacity >= 1",
            name="ck_party_roles_capacity_positive",
        ),
    )

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    party_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("parties.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    capacity: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    party: Mapped["Party"] = relationship(back_populates="roles")
    signups: Mapped[list["PartySignup"]] = relationship(
        back_populates="role", foreign_keys="PartySignup.role_id"
    )
