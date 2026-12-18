import threading
from datetime import datetime, timezone


class NoteStore:
    """Keeps notes in memory. All notes are lost when the app restarts."""

    def __init__(self):
        self._notes = {}
        self._next_id = 1
        self._lock = threading.Lock()  # waitress serves requests in several threads

    def add(self, title, content):
        with self._lock:
            note = {
                "id": self._next_id,
                "title": title,
                "content": content,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            self._notes[note["id"]] = note
            self._next_id += 1
            return note

    def list_all(self):
        with self._lock:
            return list(self._notes.values())

    def get(self, note_id):
        with self._lock:
            return self._notes.get(note_id)

    def count(self):
        with self._lock:
            return len(self._notes)

    def reset(self):
        with self._lock:
            self._notes.clear()
            self._next_id = 1


store = NoteStore()
