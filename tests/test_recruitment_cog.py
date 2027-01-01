from party_recruitment_bot.cogs.recruitment import RecruitmentCommands


def test_party_create_application_command_is_registered():
    assert RecruitmentCommands.party.name == "party"
    assert [command.name for command in RecruitmentCommands.party.commands] == ["create"]
