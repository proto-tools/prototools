from types import SimpleNamespace

import pytest

from prototools import __main__ as main_mod


def test_parse_args_defaults_to_none():
    args = main_mod._parse_args([])
    assert isinstance(args, main_mod.Namespace)
    assert args.template is None


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["-t", "function"], "function"),
        (["--template", "function"], "function"),
        (["-t", "class"], "class"),
        (["--template", "class"], "class"),
    ],
)
def test_parse_args_valid_templates(argv, expected):
    args = main_mod._parse_args(argv)
    assert args.template == expected


@pytest.mark.parametrize("bad_value", ["invalid", "module", ""])
def test_parse_args_rejects_invalid_template(bad_value):
    with pytest.raises(SystemExit) as exc_info:
        main_mod._parse_args(["--template", bad_value])
    assert exc_info.value.code == 2


def test_parse_args_help_exits_zero(capsys):
    with pytest.raises(SystemExit) as exc_info:
        main_mod._parse_args(["--help"])
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    normalized = " ".join(captured.out.split())
    assert "ProtoTools" in normalized
    assert "function, class" in normalized


def test_create_main_writes_template_to_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    source_file = tmp_path / "function_based.py"
    source_file.write_text("# function starter\n", encoding="utf-8")
    fake_package = SimpleNamespace(joinpath=lambda _name: source_file)
    monkeypatch.setattr(
        main_mod.importlib.resources, "files", lambda _pkg: fake_package
    )
    created = main_mod._create_main("function")
    assert created == tmp_path / "main.py"
    assert created.exists()
    assert created.read_text(encoding="utf-8") == "# function starter\n"


def test_create_main_raises_when_main_exists_without_force(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    existing = tmp_path / "main.py"
    existing.write_text("existing content\n", encoding="utf-8")
    with pytest.raises(FileExistsError, match="already exists"):
        main_mod._create_main("class", force=False)
    assert existing.read_text(encoding="utf-8") == "existing content\n"


def test_create_main_overwrites_when_force_is_true(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    existing = tmp_path / "main.py"
    existing.write_text("old content\n", encoding="utf-8")
    source_file = tmp_path / "class_base.py"
    source_file.write_text("class App:\n    pass\n", encoding="utf-8")
    fake_package = SimpleNamespace(joinpath=lambda _name: source_file)
    monkeypatch.setattr(
        main_mod.importlib.resources, "files", lambda _pkg: fake_package
    )
    created = main_mod._create_main("class", force=True)
    assert created == existing
    assert existing.read_text(encoding="utf-8") == "class App:\n    pass\n"


def test_main_without_template_shows_help(capsys):
    with pytest.raises(SystemExit) as exc_info:
        main_mod.main([])
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    assert "ProtoTools" in captured.out


def test_main_creates_file_and_logs_info(tmp_path, monkeypatch, caplog):
    monkeypatch.chdir(tmp_path)
    source_file = tmp_path / "function_based.py"
    source_file.write_text("print('hi')\n", encoding="utf-8")
    fake_package = SimpleNamespace(joinpath=lambda _name: source_file)
    monkeypatch.setattr(
        main_mod.importlib.resources, "files", lambda _pkg: fake_package
    )
    caplog.set_level(main_mod.logging.INFO)
    main_mod.main(["--template", "function"])
    assert (tmp_path / "main.py").read_text(encoding="utf-8") == "print('hi')\n"
    assert "Created main.py from 'function' template." in caplog.text


def test_main_logs_error_when_main_already_exists(tmp_path, monkeypatch, caplog):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "main.py").write_text("keep me\n", encoding="utf-8")
    caplog.set_level(main_mod.logging.ERROR)
    main_mod.main(["--template", "class"])
    assert (tmp_path / "main.py").read_text(encoding="utf-8") == "keep me\n"
    assert "already exists" in caplog.text
