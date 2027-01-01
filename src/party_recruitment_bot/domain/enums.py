from enum import StrEnum


class RecruitmentStatus(StrEnum):
    RECRUITING = "recruiting"
    CLOSED = "closed"


class SignupSource(StrEnum):
    SELF_SERVICE = "self_service"
    ADMIN = "admin"
