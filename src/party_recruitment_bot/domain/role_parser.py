from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RoleDefinition:
    name: str
    capacity: int | None


def parse_role_definitions(raw: str) -> list[RoleDefinition]:
    """Parse one role per line: 'Name' or 'Name | capacity'."""
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    if not lines:
        raise ValueError("Add at least one role.")
    if len(lines) > 25:
        raise ValueError("A party can have at most 25 roles.")

    roles: list[RoleDefinition] = []
    seen_names: set[str] = set()
    for line_number, line in enumerate(lines, start=1):
        name, separator, capacity_text = line.partition("|")
        name = name.strip()
        if not name:
            raise ValueError(f"Role on line {line_number} needs a name.")
        if len(name) > 100:
            raise ValueError(f"Role on line {line_number} exceeds 100 characters.")

        normalized_name = name.casefold()
        if normalized_name in seen_names:
            raise ValueError(f"Role name '{name}' is repeated.")
        seen_names.add(normalized_name)

        capacity: int | None = None
        if separator and capacity_text.strip().casefold() not in {"", "unlimited", "none"}:
            try:
                capacity = int(capacity_text.strip())
            except ValueError as exc:
                raise ValueError(
                    f"Capacity for role '{name}' must be a positive integer or 'unlimited'."
                ) from exc
            if capacity < 1:
                raise ValueError(f"Capacity for role '{name}' must be at least 1.")

        roles.append(RoleDefinition(name=name, capacity=capacity))

    return roles
