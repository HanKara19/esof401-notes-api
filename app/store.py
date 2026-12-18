# Step 1: Import the tools we need
import threading
from datetime import datetime, timezone


class NoteStore:
    """Keeps notes in memory. All data is lost when the app restarts."""

    # Step 2: Prepare the empty storage when the store is created
    def __init__(self):
        self._notes = {}
        self._next_id = 1
        self._lock = threading.Lock()

    # Step 3: Add a new note and return it
    def add(self, title, content):
        with self._lock:
            note = {
                "id": self._next_id,
                "title": title,
                "content": content,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            self._notes[self._next_id] = note
            self._next_id += 1
            return note

    # Step 4: Return all notes as a list
    def list_all(self):
        with self._lock:
            return list(self._notes.values())

    # Step 5: Return one note, or None if it does not exist
    def get(self, note_id):
        with self._lock:
            return self._notes.get(note_id)

    # Step 6: Return how many notes exist (used later for a metric)
    def count(self):
        with self._lock:
            return len(self._notes)

    # Step 7: Remove all notes (used by the tests)
    def reset(self):
        with self._lock:
            self._notes.clear()
            self._next_id = 1


# Step 8: Create one shared store for the whole application
store = NoteStore()
