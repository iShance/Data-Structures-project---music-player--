import tkinter as tk
from tkinter import messagebox, simpledialog

from data_structures import DoublyLinkedPlaylist, Stack, Queue
from database import MusicDatabase


class MusicPlayerGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Simple Music Player - Data Structures Project")
        self.root.geometry("700x400")

        # Data structures
        self.playlist = DoublyLinkedPlaylist()  # doubly linked list
        self.playback_history = Stack()          # stack
        self.playback_queue = Queue()            # queue

        # Simple SQLite database for songs and logs
        self.db = MusicDatabase("music_data.db")

        # Keep a small in-memory copy of the latest log messages for the debug window
        self._log_cache = []  # list of strings, newest first
        self.debug_window = None

        self._build_widgets()
        self._load_songs_from_db()

    # ---------------- GUI layout -----------------
    def _build_widgets(self):
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left side: playlist listbox
        playlist_frame = tk.Frame(main_frame)
        playlist_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(playlist_frame, text="Playlist").pack()

        self.playlist_listbox = tk.Listbox(playlist_frame)
        self.playlist_listbox.pack(fill=tk.BOTH, expand=True)

        # Buttons under playlist
        playlist_buttons = tk.Frame(playlist_frame)
        playlist_buttons.pack(fill=tk.X, pady=5)

        tk.Button(playlist_buttons, text="Add Song", command=self.add_song).pack(side=tk.LEFT, padx=2)
        tk.Button(playlist_buttons, text="Add Random", command=self.add_random_songs).pack(side=tk.LEFT, padx=2)
        tk.Button(playlist_buttons, text="Remove Song", command=self.remove_song).pack(side=tk.LEFT, padx=2)
        tk.Button(playlist_buttons, text="Clear Playlist", command=self.clear_playlist).pack(side=tk.LEFT, padx=2)

        # Center: controls and current song
        control_frame = tk.Frame(main_frame)
        control_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)

        tk.Label(control_frame, text="Current Song:").pack()
        self.current_song_label = tk.Label(control_frame, text="(none)", fg="blue", font=("Arial", 12, "bold"))
        self.current_song_label.pack(pady=5)

        nav_frame = tk.Frame(control_frame)
        nav_frame.pack(pady=10)

        tk.Button(nav_frame, text="<< Previous", width=12, command=self.play_previous).pack(side=tk.LEFT, padx=5)
        tk.Button(nav_frame, text="Next >>", width=12, command=self.play_next).pack(side=tk.LEFT, padx=5)

        queue_frame = tk.LabelFrame(control_frame, text="Playback Queue")
        queue_frame.pack(fill=tk.X, pady=10)

        tk.Button(queue_frame, text="Queue Selected", command=self.queue_selected_song).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(queue_frame, text="Play From Queue", command=self.play_from_queue).pack(side=tk.LEFT, padx=5, pady=5)

        history_frame = tk.LabelFrame(control_frame, text="Playback History")
        history_frame.pack(fill=tk.X, pady=10)

        tk.Button(history_frame, text="Back to Previous", command=self.go_back).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(history_frame, text="View History", command=self.view_history).pack(side=tk.LEFT, padx=5, pady=5)

        # Right side: info and debug
        info_frame = tk.Frame(main_frame)
        info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(info_frame, text="Instructions:", font=("Arial", 10, "bold")).pack(anchor="w")
        instructions = (
            "- Use 'Add Song' to add song titles to the playlist.\n"
            "- Select a song and use 'Queue Selected' to add it to the playback queue.\n"
            "- Use Next/Previous to move inside the playlist (doubly linked list).\n"
            "- 'Play From Queue' plays the song at the front of the queue.\n"
            "- 'Back to Previous' uses a stack of previously played songs.\n"
            "- 'View History' shows all previously played songs."
        )
        tk.Label(info_frame, text=instructions, justify=tk.LEFT, wraplength=220).pack(anchor="w", pady=5)

        tk.Button(info_frame, text="Open Debug View", command=self.open_debug_view).pack(anchor="w", pady=10)

        # Double-click in playlist to play directly
        self.playlist_listbox.bind("<Double-Button-1>", self.play_selected_from_playlist)

    # ---------------- Helper methods -----------------
    def _load_songs_from_db(self):
        """Load songs from the SQLite database into the linked list playlist."""
        titles = self.db.load_songs()
        for title in titles:
            self.playlist.add_song(title)
        self._update_playlist_listbox()
        if self.playlist.head is not None:
            self.playlist.current = self.playlist.head
            self.current_song_label.config(text=self.playlist.current.title)

    def _log(self, action: str, detail: str = ""):
        """Write a short entry to both the database and the in-memory cache."""
        self.db.add_log(action, detail)
        entry = f"{action}: {detail}" if detail else action
        self._log_cache.insert(0, entry)
        # keep cache small
        if len(self._log_cache) > 200:
            self._log_cache = self._log_cache[:200]
        # update debug window live
        if self.debug_window is not None:
            self.debug_window.refresh_view()

    def _update_playlist_listbox(self):
        self.playlist_listbox.delete(0, tk.END)
        for title in self.playlist.get_all_titles():
            self.playlist_listbox.insert(tk.END, title)

        # Highlight current song if possible
        index = self.playlist.get_index_of_current()
        if index != -1:
            self.playlist_listbox.selection_clear(0, tk.END)
            self.playlist_listbox.selection_set(index)
            self.playlist_listbox.activate(index)

    def _set_current_song(self, new_node):
        """Change current song and update history + label."""
        if new_node is None:
            self.playlist.current = None
            self.current_song_label.config(text="(none)")
            return

        # If there was a current song, push it to history
        old_current = self.playlist.current
        if old_current is not None and old_current is not new_node:
            self.playback_history.push(old_current.title)

        self.playlist.current = new_node
        self.current_song_label.config(text=new_node.title)
        self._update_playlist_listbox()

    # ---------------- Button callbacks -----------------
    def add_song(self):
        title = simpledialog.askstring("Add Song", "Enter song title:")
        if not title:
            return
        new_node = self.playlist.add_song(title)
        self.db.add_song(title)
        self._log("ADD_SONG", title)
        self._update_playlist_listbox()
        # If playlist was empty before, set current
        if self.playlist.current is new_node:
            self.current_song_label.config(text=new_node.title)

    def add_random_songs(self):
        """Quickly insert many fake songs for testing.

        Asks the user for a number and automatically generates that
        many song titles (e.g. "Test Song 1", "Test Song 2", ...).
        """
        count = simpledialog.askinteger(
            "Add Random Songs",
            "How many test songs do you want to add?",
            minvalue=1,
            maxvalue=200,
        )
        if not count:
            return

        existing_count = len(self.playlist.get_all_titles())
        first_new_node = None

        for i in range(count):
            title = f"Test Song {existing_count + i + 1}"
            new_node = self.playlist.add_song(title)
            if first_new_node is None:
                first_new_node = new_node
            self.db.add_song(title)
            self._log("ADD_RANDOM_SONG", title)

        self._update_playlist_listbox()
        # If list was empty before, ensure current/label show first new song
        if self.playlist.current is first_new_node:
            self.current_song_label.config(text=first_new_node.title)

    def remove_song(self):
        if self.playlist.current is None:
            messagebox.showinfo("Remove Song", "No current song to remove.")
            return
        removed = self.playlist.remove_current()
        if removed is None:
            return
        self.db.remove_song(removed.title)
        self._log("REMOVE_SONG", removed.title)
        self._update_playlist_listbox()
        if self.playlist.current is None:
            self.current_song_label.config(text="(none)")

    def clear_playlist(self):
        self.playlist.clear()
        self.playback_history = Stack()
        self.playback_queue = Queue()
        self.db.clear_songs()
        self._log("CLEAR_PLAYLIST")
        self._update_playlist_listbox()
        self.current_song_label.config(text="(none)")

    def play_next(self):
        if self.playlist.current is None:
            messagebox.showinfo("Next Song", "Playlist is empty.")
            return
        new_node = self.playlist.current.next
        if new_node is None:
            messagebox.showinfo("Next Song", "Already at the last song.")
            return
        self._set_current_song(new_node)
        self._log("NEXT", new_node.title)

    def play_previous(self):
        if self.playlist.current is None:
            messagebox.showinfo("Previous Song", "Playlist is empty.")
            return
        new_node = self.playlist.current.prev
        if new_node is None:
            messagebox.showinfo("Previous Song", "Already at the first song.")
            return
        self._set_current_song(new_node)
        self._log("PREVIOUS", new_node.title)

    def play_selected_from_playlist(self, event=None):
        selection = self.playlist_listbox.curselection()
        if not selection:
            return
        index = selection[0]
        node = self.playlist.set_current_by_index(index)
        self._set_current_song(node)
        if node is not None:
            self._log("PLAY_FROM_PLAYLIST", node.title)

    def queue_selected_song(self):
        selection = self.playlist_listbox.curselection()
        if not selection:
            messagebox.showinfo("Queue", "Please select a song from the playlist.")
            return
        index = selection[0]
        node = self.playlist.set_current_by_index(index)
        if node is None:
            return
        self.playback_queue.enqueue(node.title)
        self._log("QUEUE_SONG", node.title)
        messagebox.showinfo("Queue", f"Queued: {node.title}")

    def play_from_queue(self):
        if self.playback_queue.is_empty():
            messagebox.showinfo("Queue", "Playback queue is empty.")
            return
        title = self.playback_queue.dequeue()

        # Find this title inside the playlist and make it current
        node = self.playlist.head
        while node is not None and node.title != title:
            node = node.next
        if node is None:
            messagebox.showinfo("Queue", f"Song '{title}' is not in the playlist anymore.")
            return
        self._set_current_song(node)
        self._log("PLAY_FROM_QUEUE", title)

    def go_back(self):
        if self.playback_history.is_empty():
            messagebox.showinfo("History", "No previous song in history.")
            return
        title = self.playback_history.pop()
        node = self.playlist.head
        while node is not None and node.title != title:
            node = node.next
        if node is None:
            messagebox.showinfo("History", f"Previously played song '{title}' is not in the playlist anymore.")
            return
        self.playlist.current = node
        self.current_song_label.config(text=node.title)
        self._update_playlist_listbox()
        self._log("GO_BACK", title)

    def view_history(self):
        history_list = self.playback_history.to_list()
        if not history_list:
            messagebox.showinfo("History", "No songs in playback history.")
            return

        history_window = tk.Toplevel(self.root)
        history_window.title("Playback History")
        history_window.geometry("300x300")

        tk.Label(history_window, text="Previously played songs (newest first):").pack(pady=5)

        listbox = tk.Listbox(history_window)
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        for title in history_list:
            listbox.insert(tk.END, title)

    # ---------------- Debug window -----------------
    def open_debug_view(self):
        if self.debug_window is not None and tk.Toplevel.winfo_exists(self.debug_window):
            self.debug_window.lift()
            return
        self.debug_window = DebugWindow(self.root, self)


class DebugWindow(tk.Toplevel):
    """Small helper window that shows the internal data structures live.

    This is just for learning/testing how the linked list, queue, and stack
    change while you use the main music player.
    """

    def __init__(self, master, app: MusicPlayerGUI):  # type: ignore[name-defined]
        super().__init__(master)
        self.title("Debug View - Data Structures Live")
        self.geometry("600x350")
        self.app = app

        main = tk.Frame(self)
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Playlist view
        playlist_frame = tk.LabelFrame(main, text="Playlist (Linked List order)")
        playlist_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.playlist_listbox = tk.Listbox(playlist_frame)
        self.playlist_listbox.pack(fill=tk.BOTH, expand=True)

        # Queue and history
        middle_frame = tk.Frame(main)
        middle_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        queue_frame = tk.LabelFrame(middle_frame, text="Queue (front → back)")
        queue_frame.pack(fill=tk.BOTH, expand=True)
        self.queue_listbox = tk.Listbox(queue_frame)
        self.queue_listbox.pack(fill=tk.BOTH, expand=True)

        history_frame = tk.LabelFrame(middle_frame, text="History (newest → oldest)")
        history_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        self.history_listbox = tk.Listbox(history_frame)
        self.history_listbox.pack(fill=tk.BOTH, expand=True)

        # Log view
        log_frame = tk.LabelFrame(main, text="Log (latest first)")
        log_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.log_listbox = tk.Listbox(log_frame)
        self.log_listbox.pack(fill=tk.BOTH, expand=True)

        button_bar = tk.Frame(self)
        button_bar.pack(fill=tk.X, pady=5)
        tk.Button(button_bar, text="Refresh", command=self.refresh_view).pack(side=tk.LEFT, padx=5)

        self.refresh_view()

    def refresh_view(self):
        # Playlist
        self.playlist_listbox.delete(0, tk.END)
        for title in self.app.playlist.get_all_titles():
            marker = ""
            if self.app.playlist.current and self.app.playlist.current.title == title:
                marker = "  <-- current"
            self.playlist_listbox.insert(tk.END, title + marker)

        # Queue
        self.queue_listbox.delete(0, tk.END)
        for title in self.app.playback_queue.to_list():
            self.queue_listbox.insert(tk.END, title)

        # History
        self.history_listbox.delete(0, tk.END)
        for title in self.app.playback_history.to_list():
            self.history_listbox.insert(tk.END, title)

        # Logs from cache + database (database newest first)
        self.log_listbox.delete(0, tk.END)
        # combine cache with db (db returns newest first)
        db_logs = self.app.db.get_logs(limit=50)
        for action, detail, created_at in db_logs:
            text = f"[{created_at}] {action} - {detail}" if detail else f"[{created_at}] {action}"
            self.log_listbox.insert(tk.END, text)


def main():
    root = tk.Tk()
    app = MusicPlayerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
