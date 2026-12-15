from prototools.inputs.password import password_input


def test_password_input(monkeypatch):
    monkeypatch.setattr("prototools.inputs.password.getpass", lambda prompt: "secret")
    assert password_input() == "secret"


def test_password_input_custom_prompt(monkeypatch):
    prompts = []

    def fake_getpass(prompt):
        prompts.append(prompt)
        return "secret"

    monkeypatch.setattr("prototools.inputs.password.getpass", fake_getpass)
    assert password_input("Enter password: ") == "secret"
    assert prompts == ["Enter password: "]
