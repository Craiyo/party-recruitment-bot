from sqlalchemy import UniqueConstraint
from sqlalchemy.orm import configure_mappers

from party_recruitment_bot.db import Base, Party, PartyEvent, PartyRole, PartySignup


def test_expected_database_tables_are_registered() -> None:
    assert set(Base.metadata.tables) == {
        "parties",
        "party_roles",
        "party_signups",
        "party_events",
    }


def test_player_can_only_have_one_active_role_per_party() -> None:
    constraints = Base.metadata.tables["party_signups"].constraints
    assert any(
        isinstance(constraint, UniqueConstraint)
        and set(constraint.columns.keys()) == {"party_id", "player_id"}
        for constraint in constraints
    )


def test_role_foreign_key_has_covering_index() -> None:
    indexes = Base.metadata.tables["party_signups"].indexes
    assert any(
        tuple(column.name for column in index.columns) == ("role_id", "party_id")
        for index in indexes
    )


def test_orm_relationships_resolve() -> None:
    configure_mappers()
    assert Party.roles.property.back_populates == "party"
    assert PartyRole.party.property.back_populates == "roles"
    assert PartySignup.party.property.back_populates == "signups"
    assert PartyEvent.__tablename__ == "party_events"
