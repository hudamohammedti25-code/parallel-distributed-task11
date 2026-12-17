"""
Name Service and Directory Service (Parallel and Distributed Systems, Session 11)

Student : Huda Mohammed Shueai Gamil Mohammed
ID      : 20250040220

NameService      : maps a resource name to a location (IP address or file path).
DirectoryService : stores an object together with metadata (role, status, ...).
Both services are thread-safe, so concurrent clients can register, resolve and
update entries without corrupting the shared dictionaries.
"""
import threading
from copy import deepcopy


class NameNotFoundError(KeyError):
    """Raised when a name is not registered in the Name Service."""
    def __str__(self):               # KeyError would add extra quotes around the message
        return str(self.args[0])


class ObjectNotFoundError(KeyError):
    """Raised when an object is not registered in the Directory Service."""
    def __str__(self):
        return str(self.args[0])


class DuplicateEntryError(ValueError):
    """Raised when registering a name or object that already exists."""


def _clean(key):
    """Validate and normalise a name: trimmed and case-insensitive (like DNS)."""
    if not isinstance(key, str) or not key.strip():
        raise ValueError("Name must be a non-empty string")
    return key.strip().lower()


class NameService:
    """Maps names to locations."""

    def __init__(self):
        self._table = {}                  # normalised name -> location
        self._lock = threading.RLock()    # protects the table against concurrent access

    def register(self, name, location):
        """Register a new name. Use update() to change an existing one."""
        key = _clean(name)
        if not isinstance(location, str) or not location.strip():
            raise ValueError("Location must be a non-empty string")
        with self._lock:
            if key in self._table:
                raise DuplicateEntryError(f"'{name}' is already registered")
            self._table[key] = location.strip()

    def resolve(self, name):
        """Return the location of a name, or raise NameNotFoundError."""
        key = _clean(name)
        with self._lock:
            if key not in self._table:
                raise NameNotFoundError(f"Name '{name}' not found")
            return self._table[key]

    def update(self, name, new_location):
        """Dynamically change the location of an existing name."""
        key = _clean(name)
        if not isinstance(new_location, str) or not new_location.strip():
            raise ValueError("Location must be a non-empty string")
        with self._lock:
            if key not in self._table:
                raise NameNotFoundError(f"Name '{name}' not found")
            old = self._table[key]
            self._table[key] = new_location.strip()
            return old

    def unregister(self, name):
        key = _clean(name)
        with self._lock:
            if key not in self._table:
                raise NameNotFoundError(f"Name '{name}' not found")
            del self._table[key]

    def list_all(self):
        with self._lock:
            return dict(self._table)


class DirectoryService:
    """Stores objects with attributes (metadata)."""

    def __init__(self):
        self._objects = {}                # normalised id -> attribute dictionary
        self._lock = threading.RLock()

    def register(self, object_id, **attributes):
        """Register an object with attributes, e.g. register('john', role='admin')."""
        key = _clean(object_id)
        with self._lock:
            if key in self._objects:
                raise DuplicateEntryError(f"Object '{object_id}' is already registered")
            self._objects[key] = dict(attributes)

    def search(self, object_id):
        """Return a copy of the metadata of an object (the stored data stays protected)."""
        key = _clean(object_id)
        with self._lock:
            if key not in self._objects:
                raise ObjectNotFoundError(f"Object '{object_id}' not found")
            return deepcopy(self._objects[key])

    def update(self, object_id, **changes):
        """Add or change attributes of an existing object; other attributes are kept."""
        key = _clean(object_id)
        with self._lock:
            if key not in self._objects:
                raise ObjectNotFoundError(f"Object '{object_id}' not found")
            self._objects[key].update(changes)
            return deepcopy(self._objects[key])

    def find_by_attribute(self, attribute, value):
        """Return the ids of all objects whose attribute equals value."""
        with self._lock:
            return sorted(k for k, attrs in self._objects.items() if attrs.get(attribute) == value)

    def unregister(self, object_id):
        key = _clean(object_id)
        with self._lock:
            if key not in self._objects:
                raise ObjectNotFoundError(f"Object '{object_id}' not found")
            del self._objects[key]
