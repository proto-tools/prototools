.. _building_a_terminal_jukebox:

Building a Terminal Jukebox
===========================

In this tutorial, you will build a simple terminal jukebox using prototools.

This example combines persistent data storage, interactive menus, terminal
colorization, progress indicators, and keyboard input control to create a
command-line music player simulation.

.. admonition:: What You Will Learn

   By the end of this tutorial, you will be able to:

   - Define structured data models using ``TypedDict``.
   - Store and retrieve records using ``ProtoDB``.
   - Build interactive menus dynamically with ``Menu``.
   - Customize terminal output using color helpers and ``textbox``.
   - Display animated progress indicators with ``progressbar``.
   - Temporarily disable keyboard input using ``Keyboard.ignore_input()``.
   - Simulate playback using Python's ``time.sleep``.

Setup
-----

Create ``jukebox.py`` and import the required modules:

.. code-block:: python

   from time import sleep
   from typing import TypedDict, cast

   from prototools.colors import cyan, green, gruvbox, magenta, yellow
   from prototools.core import progressbar
   from prototools.databases import ProtoDB
   from prototools.keyboard import Keyboard
   from prototools.menu import Menu
   from prototools.utils import text_align, textbox

The example uses Python's ``TypedDict`` to describe song records and ``cast``
to provide static type information when retrieving data from the database.

Defining the Song Data Model
----------------------------

Define a Song type using ``TypedDict`` to describe the structure of each music
record.

Each song contains a ``title``, ``artist``, and ``duration``:

.. code-block:: python

   class Song(TypedDict):
       title: str
       artist: str
       duration: float

This provides a clear structure for the records stored in ``ProtoDB`` and makes
accessing song attributes more predictable.

Loading the Music Library
-------------------------

Use ``ProtoDB`` to load the song collection from a persistent database.

.. literalinclude:: ../../../examples/tutorials/data/songs.pdb
   :caption: songs.pdb

In this example, the database operates in list mode, allowing the application
to retrieve the stored records using ``get_list()``:

.. code-block:: python
   :emphasize-lines: 2-3

   def main() -> None:
       db = ProtoDB("./examples/tutorials/songs.pdb", mode="list")
       songs = cast(list[Song], db.get_list())

The ``cast`` function tells static type checkers to treat the retrieved records
as ``list[Song]``. It does not perform runtime validation or transform the
underlying data.

Displaying Playback Progress
----------------------------

Define a ``play`` function to simulate playing a selected track.

First, use ``text_align`` to display a centered playback heading and ``textbox``
to show the current song.

Then, use ``progressbar`` to display an animated progress indicator.
The ``Keyboard.ignore_input()`` context manager temporarily prevents keyboard
input from interfering with the playback simulation:

.. code-block:: python

   def play(now: str, duration: float, *, width: int = 56, fps: int = 10) -> None:
       print(text_align("Now playing ...", fg=cyan, bg=magenta, width=width))
       print(textbox(now, light=False, fg=cyan, bg=magenta, width=width, ml=1))
       with Keyboard.ignore_input():
           for _ in progressbar(
               range(round(duration * fps)),
               width=width - 11,
               units=False,
               spinner_color=gruvbox.bright.yellow,
               fg=gruvbox.yellow,
               bg=gruvbox.normal.yellow,
           ):
               sleep(1 / fps)

The ``fps`` parameter controls the number of progress updates per second.
Multiplying the duration by this value determines the number of iterations
required to simulate playback.

The ``sleep`` function introduces a short delay between updates, making the
progress indicator advance over time.

Building the Interactive Jukebox
--------------------------------

Create a ``Menu`` instance and customize its appearance using the available
color helpers and border options.

Next, iterate over the songs retrieved from the database and dynamically
register each track as a menu item.

Each option displays the track duration, title, and artist.
Selecting an option invokes play with the corresponding song information:

.. code-block:: python
   :emphasize-lines: 4-11

   def main() -> None:
       db = ProtoDB("./examples/tutorials/data/songs.pdb", mode="list")
       songs = cast(list[Song], db.get_list())
       menu = Menu(
           title=yellow("Jukebox"),
           subtitle=yellow("Simple CLI Jukebox"),
           color=magenta,
           border="double",
           prologue=yellow("Available Tracks:"),
           epilogue=yellow("Use j/k to navigate - Enter to play."),
       )
       for song in songs:
           now, duration = f"{song['title']} - {song['artist']}", song["duration"]
           label = f"{green(f'[{duration:.2f} s]')} {cyan(now)}"
           menu.add_item((label, play, (now, duration)))
       menu.run()

Using ``menu.add_item()`` inside the loop allows the application to generate
its options dynamically from the database instead of defining each track manually.

Source Code
-----------

.. literalinclude:: ../../../examples/tutorials/jukebox.py
   :caption: examples/tutorials/jukebox.py

Conclusion
----------

You have built a terminal jukebox simulation by combining several ``prototools``
features:

- **Structured Data:** ``TypedDict`` defines the structure of song records.
- **Database:** ``ProtoDB`` retrieves the music library from persistent storage.
- **Menus:** ``Menu`` dynamically generates interactive track selections.
- **Colorization:** Color helpers customize labels and playback messages.
- **Console Components:** ``textbox`` and ``text_align`` organize terminal output.
- **Progress Indicators:** ``progressbar`` visualizes playback progress.
- **Keyboard Control:** ``Keyboard.ignore_input()`` temporarily suppresses input
  during playback.
- **Timing:** ``sleep`` simulates the duration of each track.

Next Steps
----------

Now that you have a working terminal jukebox, try extending it with a few
practical improvements:

- **Add a playlist:** Allow users to organize tracks into different playlists
  and switch between them using nested menus.
- **Manage the music library:** Add options to insert, update, and remove songs
  from the ProtoDB database.
- **Display playback information:** Show elapsed time, remaining time, and track
- metadata while a song is playing.
- **Add playback controls:** Implement pause, resume, and skip functionality
  using keyboard events.
- **Improve the interface:** Experiment with different color palettes, borders,
  and progress bar styles to create a customized jukebox experience.
