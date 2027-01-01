from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ...domain.enums import RecruitmentStatus
from ..base import Base

if TYPE_CHECKING:
    from .role import PartyRole
    from .signup import PartySignup


class Party(Base):
    __tablename__ = "parties"
    __table_args__ = (
        CheckConstraint("status IN ('recruiting', 'closed')", name="ck_parties_status"),
        UniqueConstraint("guild_id", "id", name="uq_parties_guild_id_id"),
    )

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    guild_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    creator_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    channel_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    thread_id: Mapped[int | None] = mapped_column(BigInteger)
    message_id: Mapped[int | None] = mapped_column(BigInteger)
    title: Mapped[str] = mapped_column(String(1000), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    footer: Mapped[str] = mapped_column(String(2000), nullable=False, default="")
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default=RecruitmentStatus.RECRUITING
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    roles: Mapped[list["PartyRole"]] = relationship(
        back_populates="party",
        cascade="all, delete-orphan",
        order_by="PartyRole.position",
    )
    signups: Mapped[list["PartySignup"]] = relationship(
        back_populates="party", cascade="all, delete-orphan"
    )
