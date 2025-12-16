# Music Player – Data Structures Project

A simple GUI Music Player built for a Data Structures course | For NMU

---

## Screenshots

![Main Window](https://github.com/user-attachments/assets/c7995f93-924b-4dad-acfa-a0b02b5e44b1)

![Debug View](https://github.com/user-attachments/assets/ed9be971-7b24-447c-970d-cb950d53c3cc)

![Project Spec](https://github.com/user-attachments/assets/b6985834-1d53-4ffd-bc49-b6a872d00d82)

---

## Technologies Used

- **Language:** Python 3
- **GUI:** Tkinter
- **Database:** SQLite (via `sqlite3`) – stores songs and an action log
- **Environment:** Desktop application (no console UI)

---

## Main Features

- **Song Management**
  - Add songs manually
  - Add many **random test songs** with one click
  - Remove current song
  - Clear entire playlist

- **Playlist Navigation**
  - Next / Previous song buttons
  - Double‑click a song to play it directly

- **Playback Queue**
  - Queue any playlist song to play later
  - Play the song at the **front of the queue**

- **Playback History**
  - Go back to the **previously played song**
  - View a window with all previously played songs

- **Live Debug View**
  - Separate window that shows, **in real time**:
    - Playlist order and current song
    - Queue contents (front → back)
    - Playback history (newest → oldest)
    - Action log loaded from the SQLite database

---

## Data Structures Used

- **Doubly Linked List** – playlist implementation
  - Each node represents a song (`SongNode`)
  - Supports move **next/previous**, remove current, and traversal
  - Implemented in `data_structures.py` as `DoublyLinkedPlaylist`

- **Stack** – playback history
  - Stores titles of previously played songs
  - `push` when moving to a new song, `pop` when going **Back to Previous**
  - Implemented in `data_structures.py` as `Stack`

- **Queue** – playback queue
  - `enqueue` when a song is queued, `dequeue` when played from queue
  - Shows upcoming songs in order (front → back)
  - Implemented in `data_structures.py` as `Queue`

- **SQLite Tables** (not a data structure topic, but used for persistence)
  - `songs` – saves all playlist songs so they load on next run
  - `logs` – saves actions like adding/removing songs, navigation, queue, etc.

---

## Project Structure (Main Files)

- `music_player_gui.py` – main Tkinter GUI, buttons, windows, and event logic
- `data_structures.py` – implementations of Doubly Linked List, Stack, and Queue
- `database.py` – small SQLite wrapper for songs and action logs
- `README.md` – this file

---

## How to Run

1. Install Python 3.
2. Open a terminal in the project folder.
3. Run:
   ```bash
   py music_player_gui.py
   ```
4. Use **Add Random** to quickly create many songs, then open **Debug View** to see how the data structures change live.
