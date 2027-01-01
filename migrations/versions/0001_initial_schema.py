"""Initial party, role, signup, and audit schema."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "parties",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("guild_id", sa.BigInteger(), nullable=False),
        sa.Column("creator_id", sa.BigInteger(), nullable=False),
        sa.Column("channel_id", sa.BigInteger(), nullable=False),
        sa.Column("thread_id", sa.BigInteger(), nullable=True),
        sa.Column("message_id", sa.BigInteger(), nullable=True),
        sa.Column("title", sa.String(length=1000), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("footer", sa.String(length=2000), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("status IN ('recruiting', 'closed')", name="ck_parties_status"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("guild_id", "id", name="uq_parties_guild_id_id"),
    )
    op.create_index("ix_parties_guild_id", "parties", ["guild_id"])
    op.create_index("ix_parties_creator_id", "parties", ["creator_id"])

    op.create_table(
        "party_roles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("party_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("capacity", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("position >= 1", name="ck_party_roles_position_positive"),
        sa.CheckConstraint(
            "capacity IS NULL OR capacity >= 1",
            name="ck_party_roles_capacity_positive",
        ),
        sa.ForeignKeyConstraint(["party_id"], ["parties.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("party_id", "position", name="uq_party_roles_party_position"),
        sa.UniqueConstraint("party_id", "name", name="uq_party_roles_party_name"),
        sa.UniqueConstraint("id", "party_id", name="uq_party_roles_id_party"),
    )

    op.create_table(
        "party_signups",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("party_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("player_name", sa.String(length=100), nullable=False),
        sa.Column("source", sa.String(length=20), nullable=False),
        sa.Column("added_by", sa.BigInteger(), nullable=True),
        sa.Column(
            "joined_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("source IN ('self_service', 'admin')", name="ck_party_signups_source"),
        sa.ForeignKeyConstraint(["party_id"], ["parties.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["role_id", "party_id"],
            ["party_roles.id", "party_roles.party_id"],
            ondelete="CASCADE",
            name="fk_party_signups_role_party",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("party_id", "player_id", name="uq_party_signups_party_player"),
    )
    op.create_index("ix_party_signups_role_id", "party_signups", ["role_id"])

    op.create_table(
        "party_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("party_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("guild_id", sa.BigInteger(), nullable=False),
        sa.Column("event_type", sa.String(length=32), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=True),
        sa.Column("actor_id", sa.BigInteger(), nullable=True),
        sa.Column("role_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "occurred_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["party_id"], ["parties.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    for column in ("party_id", "guild_id", "event_type", "player_id", "occurred_at"):
        op.create_index(f"ix_party_events_{column}", "party_events", [column])

    for table in ("parties", "party_roles", "party_signups", "party_events", "alembic_version"):
        op.execute(f'ALTER TABLE public.{table} ENABLE ROW LEVEL SECURITY')


def downgrade() -> None:
    op.drop_table("party_events")
    op.drop_index("ix_party_signups_role_id", table_name="party_signups")
    op.drop_table("party_signups")
    op.drop_table("party_roles")
    op.drop_index("ix_parties_creator_id", table_name="parties")
    op.drop_index("ix_parties_guild_id", table_name="parties")
    op.drop_table("parties")
