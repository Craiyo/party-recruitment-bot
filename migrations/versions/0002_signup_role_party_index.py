"""Index role/party columns used by signup foreign key and lookups."""

from alembic import op

revision = "0002_signup_role_party_index"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index(
        "ix_party_signups_role_party",
        "party_signups",
        ["role_id", "party_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_party_signups_role_party", table_name="party_signups")
