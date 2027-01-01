from party_recruitment_bot.domain.enums import RecruitmentStatus, SignupSource


def test_domain_enums() -> None:
    assert RecruitmentStatus.RECRUITING.value == "recruiting"
    assert SignupSource.ADMIN.value == "admin"
