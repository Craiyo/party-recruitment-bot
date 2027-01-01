class RecruitmentError(Exception):
    """Base class for expected recruitment-domain failures."""


class PartyNotFound(RecruitmentError):
    pass


class PartyClosed(RecruitmentError):
    pass


class RoleNotFound(RecruitmentError):
    pass


class RoleFull(RecruitmentError):
    pass


class AlreadySignedUp(RecruitmentError):
    pass


class NotSignedUp(RecruitmentError):
    pass
