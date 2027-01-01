import pytest

from party_recruitment_bot.domain.role_parser import parse_role_definitions


def test_parse_role_names_and_capacities():
    roles = parse_role_definitions("Tank | 1\nHealer | 2\nDPS | unlimited")

    assert [(role.name, role.capacity) for role in roles] == [
        ("Tank", 1),
        ("Healer", 2),
        ("DPS", None),
    ]


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "Tank | 0",
        "Tank | -1",
        "Tank | many",
        "Tank\n tank ",
        "| 2",
    ],
)
def test_reject_invalid_role_definitions(raw):
    with pytest.raises(ValueError):
        parse_role_definitions(raw)


def test_reject_more_than_25_roles():
    raw = "\n".join(f"Role {number}" for number in range(26))

    with pytest.raises(ValueError, match="at most 25"):
        parse_role_definitions(raw)
