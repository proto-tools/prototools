# ProtoTools

<p align="center">
  <img src="https://raw.githubusercontent.com/proto-tools/prototools/main/docs/source/_static/logo.png" alt="ProtoTools Logo">
</p>

<p align="center">
  <a href="./CODE_OF_CONDUCT.md"><img src="https://img.shields.io/badge/Contributor%20Covenant-3.0-4baaaa.svg" alt="Contributor Covenant"></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
  <img src="https://img.shields.io/pypi/v/prototools" alt="PyPI Version">
  <img alt="PyPI Downloads" src="https://img.shields.io/pypi/dm/prototools">
  <img src="https://img.shields.io/maintenance/yes/2026" alt="maintenance">
</p>

`prototools` is a toolkit for building interactive command-line applications
and terminal user interfaces.

## Installation

`prototools` is available on [PyPI](https://pypi.org/project/prototools/) under
the MIT license.

> [!IMPORTANT]
> Using a virtual environment is strongly recommended to keep dependencies isolated.

### Using `uv` (Recommended)

First, make sure you have `uv` installed.

Before installing `prototools`, you need to initialize a Python project.
You can either create a new project or initialize one in an existing directory.

Create a new project:

```bash
uv init <project-name>
cd <project-name>
```

Initialize an existing directory:

```bash
uv init
```

Both commands generate a `pyproject.toml` file, which `uv` uses to manage
project dependencies and configuration.

Once your project is initialized, you can manage `prototools` using the
following commands:

| Command                                | Description                      |
| -------------------------------------- | -------------------------------- |
| `uv add prototools`                    | Install the package              |
| `uv lock --upgrade-package prototools` | Upgrade the package              |
| `uv sync`                              | Synchronize project dependencies |
| `uv remove prototools`                 | Uninstall the package            |

## Using standard `pip`

- Create a virtual environment: `python -m venv .venv`.
- Activate the virtual environment:
  - Linux/macOS: `source .venv/bin/activate`.
  - Windows: `.venv\Scripts\activate`.

Then use the following commands:

| Command                                      | Description           |
| -------------------------------------------- | --------------------- |
| `python -m pip install prototools`           | Install the package   |
| `python -m pip install --upgrade prototools` | Upgrade the package   |
| `python -m pip uninstall prototools`         | Uninstall the package |

## Quick Start

`prototools` provides starter templates to help you bootstrap your application.

- Generate `main.py` file using the function template:

  ```bash
  prototools --template function
  ```

- Alternatively, generate a class-based starter:

  ```bash
  prototools --template class
  ```

Then run your generated entry point:

```bash
uv run main.py
```

> [!NOTE]
> If `main.py` already exists, `prototools` reports an error instead of
> overwriting it. If you use an activated virtual environment with `pip`, run
> `python -m prototools --template function` and `python main.py`.

## Documentation

For detailed information about installation, usage, and available features,
please refer to the [Official Documentation](https://proto-tools.github.io/prototools/)

## Contribution

Contributions are welcome! Whether it's suggesting new features, reporting bugs,
improving documentation, or submitting pull requests, every contribution is
valuable and appreciated.

If you find a bug or have a feature request, please open an
[issue](https://github.com/proto-tools/prototools/issues).

> [!TIP]
> See also the [Contributing Guide](./CONTRIBUTING.md) and our
> [Code of Conduct](./CODE_OF_CONDUCT.md) to get started.
