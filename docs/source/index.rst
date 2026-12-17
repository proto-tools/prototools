.. toctree::
   :hidden:
   :maxdepth: 2

   Home <self>
   Tutorials <tutorials/index>
   Guides <guides/index>
   Explanation <explanation/index>

.. toctree::
   :hidden:
   :caption: API Reference
   :maxdepth: 3

   modules

.. toctree::
   :hidden:
   :caption: Project
   :maxdepth: 2

   License <about/license>
   Contributing <about/contributing>
   Code of Conduct <about/code_of_conduct>

ProtoTools
==========

.. image:: _static/logo.png
   :alt: ProtoTools Logo
   :align: center
   :width: 215px

``prototools`` is a toolkit for building interactive command-line applications
and terminal user interfaces.

.. raw:: html

   <p align="center">
     <a href="about/code_of_conduct.html"><img src="https://img.shields.io/badge/Contributor%20Covenant-3.0-4baaaa.svg" alt="Contributor Covenant"></a>
     <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
     <img src="https://img.shields.io/pypi/v/prototools" alt="PyPI Version">
     <img src="https://img.shields.io/pypi/dm/prototools" alt="PyPI Downloads">
     <img src="https://img.shields.io/maintenance/yes/2026" alt="maintenance">
   </p>

Installation
------------

``prototools`` is available on `PyPI <https://pypi.org/project/prototools/>`_ under the MIT license.

.. important::

   Using a virtual environment is strongly recommended to keep dependencies isolated.

Using ``uv`` (recommended)
^^^^^^^^^^^^^^^^^^^^^^^^^^

First, make sure you have `uv <https://docs.astral.sh/uv/>`_ installed.

Before installing ``prototools``, initialize a Python project.
You can either create a new project or initialize an existing directory.

Create a new project:

.. code-block:: console

   uv init <project-name>
   cd <project-name>

Initialize an existing directory:

.. code-block:: console

   uv init

Both commands generate a ``pyproject.toml`` file, which ``uv`` uses to manage
project dependencies and configuration.

Once your project is initialized, you can manage ``prototools`` using the
following commands:

.. list-table::
   :header-rows: 1

   * - Command
     - Description
   * - ``uv add prototools``
     - Install the package
   * - ``uv lock --upgrade-package prototools``
     - Upgrade the package
   * - ``uv sync``
     - Synchronize project dependencies
   * - ``uv remove prototools``
     - Uninstall the package

Using standard ``pip``
^^^^^^^^^^^^^^^^^^^^^^

- Create a virtual environment: ``python -m venv .venv``.
- Activate the virtual environment:

   - Linux/macOS: ``source .venv/bin/activate``.
   - Windows: ``.venv\Scripts\activate``.

Then use the following commands:

.. list-table::
   :header-rows: 1

   * - Command
     - Description
   * - ``python -m pip install prototools``
     - Install the package
   * - ``python -m pip install --upgrade prototools``
     - Upgrade the package
   * - ``python -m pip uninstall prototools``
     - Uninstall the package

Quick Start
-----------

``prototools`` provides starter templates to help you bootstrap your application.

- Generate ``main.py`` file using the function template:

  .. code-block:: console

     prototools --template function

- Alternatively, generate a class-based starter:

  .. code-block:: console

     prototools --template class

Then run your generated entry point:

.. code-block:: console

   uv run main.py

.. note::

   If ``main.py`` already exists, ``prototools`` reports an error instead of
   overwriting it. If you use an activated virtual environment with ``pip``, run
   ``python -m prototools --template function`` and ``python main.py``.

Contribution
------------

Contributions are welcome! Whether it's suggesting new features, reporting bugs,
improving documentation, or submitting pull requests, every contribution is
valuable and appreciated.

If you find a bug or have a feature request, please open an 
`issue <https://github.com/proto-tools/docs/issues>`_.

.. seealso::

   * :doc:`Contributing Guide <about/contributing>`
   * :doc:`Code of Conduct <about/code_of_conduct>`.

