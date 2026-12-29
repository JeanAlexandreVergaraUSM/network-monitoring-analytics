from app.agent import main


def test_agent_initialization(capsys):
    main()

    output = capsys.readouterr().out

    assert "Monitoring agent initialized." in output
