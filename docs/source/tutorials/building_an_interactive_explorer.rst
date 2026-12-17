.. _building_an_interactive_explorer:

Building an Interactive Explorer
================================

In this tutorial, you will build an interactive command-line explorer using
``prototools`` to browse The Zen of Python, Python contributors, popular
libraries, and the current version string.

This guide shows how to structure nested menus with ``SubmenuItem`` and
``FunctionItem``, style text with color helpers, and render framed output with
``Box`` and ``OrnateBox``.

.. admonition:: What You Will Learn

   By the end of this tutorial, you will be able to:

   - Build hierarchical menus with ``Menu``, ``SubmenuItem``, and ``FunctionItem``.
   - Pass positional (``args``) and keyword (``kwargs``) arguments to menu
     actions.
   - Apply terminal colors using ``cyan``, ``green``, ``magenta``, and
     ``yellow`` from ``prototools.colors``.
   - Format single-block and multi-line output with ``Box`` and ``OrnateBox``.

Project Setup
-------------

Create ``explorer.py`` and import the required modules:

.. code-block:: python

   from typing import Final

   from prototools.colors import cyan, green, magenta, yellow
   from prototools.components import Box, OrnateBox
   from prototools.menu import FunctionItem, Menu, SubmenuItem

Defining Data and Styled Lists
------------------------------

Define ``VERSION``, the Zen text block, and formatted lists for contributors
and libraries using ``green`` color:

.. code-block:: python
   :emphasize-lines: 1, 3, 13, 30

   VERSION: Final[str] = "Current version: 0.1.6"

   CONTRIBUTORS: Final[list[str]] = [
       f"{green('Guido Van Rossum')}: Creator of Python programming language",
       f"{green('Tim Peters')}: Author of 'The Zen of Python' and the Timsort algorithm",
       f"{green('Adrian Holovaty')}: Co-creator of Django web framework",
       f"{green('Jacob Kaplan-Moss')}: Co-creator of Django web framework",
       f"{green('Wes McKinney')}: Creator of the pandas data analysis library",
       f"{green('Pauli Virtanen')}: Lead developer and major contributor to SciPy",
       f"{green('Armin Ronacher')}: Creator of Flask web framework and Jinja2",
   ]

   LIBRARIES: Final[list[str]] = [
       f"{green('BeautifulSoup')}: HTML/XML parsing & web scraping",
       f"{green('Django')}: Full-stack web framework",
       f"{green('Flask')}: Lightweight micro web framework",
       f"{green('Matplotlib')}: Data visualization & plotting",
       f"{green('NLTK')}: Natural Language Processing (NLP)",
       f"{green('NumPy')}: Numerical computing & arrays",
       f"{green('OpenCV')}: Computer vision & image/video processing",
       f"{green('Pandas')}: Data manipulation & tabular analysis",
       f"{green('Pillow')}: Basic image editing & processing",
       f"{green('PyGame')}: 2D game development",
       f"{green('Requests')}: Simple HTTP requests",
       f"{green('SQLAlchemy')}: SQL toolkit & ORM",
       f"{green('SciPy')}: Scientific & technical computing",
       f"{green('TensorFlow')}: Machine learning & AI",
   ]

   TEXT: Final[str] = """\
       Beautiful is better than ugly.
       Explicit is better than implicit.
       Simple is better than complex.
       Complex is better than complicated.
       Flat is better than nested.
       Sparse is better than dense.
       Readability counts.
       Special cases aren't special enough to break the rules.
       Although practicality beats purity.
       Errors should never pass silently.
       Unless explicitly silenced.
       In the face of ambiguity, refuse the temptation to guess.
       There should be one-- and preferably only one --obvious way to do it.
       Although that way may not be obvious at first unless you're Dutch.
       Now is better than never.
       Although never is often better than *right* now.
       If the implementation is hard to explain, it's a bad idea.
       If the implementation is easy to explain, it may be a good idea.
       Namespaces are one honking great idea -- let's do more of those!
   """

Defining Display Handlers
-------------------------

Define ``zen`` to print the Zen text inside an ``OrnateBox`` tinted yellow, and
``show`` to render strings inside a ``Box`` or print each line of a list:

.. code-block:: python

   def zen() -> None:
       print(OrnateBox(text=yellow(TEXT)).to_str())


   def show(text: str) -> None:
       if isinstance(text, str):
           print(Box(text=text).to_str())
       else:
           for line in text:
               print(line)

Building Submenus and the Main Menu
-----------------------------------

Create child menus (``menu_zen`` and ``menu_users``) and attach them to the
main ``Menu`` using ``SubmenuItem`` and ``FunctionItem`` before calling
``menu.run()``:

.. code-block:: python
   :emphasize-lines: 2, 3, 10-13, 16

   def main() -> None:
       menu_zen = Menu(title=yellow("Zen of Python"), items=(("Show zen", zen),))
       menu_users = Menu(
           title=cyan("Contributors"),
           items=(("List of contributors", show, (CONTRIBUTORS,)),),
       )
       menu = Menu(
           title=magenta("Prototools"),
           items=(
               SubmenuItem("The Zen of Python", submenu=menu_zen),
               SubmenuItem("Python Contributors", submenu=menu_users),
               FunctionItem("Libraries", show, kwargs={"text": LIBRARIES}),
               FunctionItem("Prototools version", show, kwargs={"text": VERSION}),
           ),
       )
       menu.run()

Source Code
-----------

.. literalinclude:: ../../../examples/tutorials/explorer.py
   :caption: examples/tutorials/explorer.py

Conclusion
----------

You built a multi-level terminal explorer with ``prototools``:

- **Colors:** Styled titles and highlights with ``cyan``, ``green``,
  ``magenta``, and ``yellow``.
- **Containers:** Framed output with ``Box`` and ``OrnateBox`` via
  ``.to_str()``.
- **Navigation:** Linked submenus via ``SubmenuItem`` and bound callbacks via
  ``FunctionItem``.
- **Arguments:** Passed arguments to handlers using tuple args and ``kwargs``.

Next Steps
----------

Try extending the explorer with these enhancements:

- **Add a search or filter option:** Add a ``FunctionItem`` that filters
  ``libraries`` or ``contributors`` by a user-entered keyword.
- **Keep version dynamic:** Read the installed package version dynamically
  instead of hardcoding ``"Current version: 0.1.6"``.
- **Organize data into modules:** Move ``contributors``, ``libraries``, and
  ``text`` into a separate data module as your application grows.
