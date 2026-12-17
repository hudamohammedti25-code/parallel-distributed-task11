import sys, os, threading, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services import *


class TestNameService(unittest.TestCase):
    def setUp(self):
        self.ns = NameService()
        self.ns.register("example.com", "192.168.1.1")
        self.ns.register("backup-storage", "/mnt/backup-01")

    def test_resolve_ip_and_path(self):
        self.assertEqual(self.ns.resolve("example.com"), "192.168.1.1")
        self.assertEqual(self.ns.resolve("backup-storage"), "/mnt/backup-01")

    def test_case_insensitive(self):
        self.assertEqual(self.ns.resolve("  EXAMPLE.com "), "192.168.1.1")

    def test_unknown_name(self):
        with self.assertRaises(NameNotFoundError):
            self.ns.resolve("missing")

    def test_duplicate_rejected(self):
        with self.assertRaises(DuplicateEntryError):
            self.ns.register("example.com", "1.1.1.1")

    def test_update_returns_old_and_changes(self):
        self.assertEqual(self.ns.update("example.com", "10.1.1.1"), "192.168.1.1")
        self.assertEqual(self.ns.resolve("example.com"), "10.1.1.1")

    def test_update_unknown(self):
        with self.assertRaises(NameNotFoundError):
            self.ns.update("missing", "1.1.1.1")

    def test_invalid_input(self):
        for bad in ("", "   ", None, 5):
            with self.assertRaises(ValueError):
                self.ns.register(bad, "1.1.1.1")
        with self.assertRaises(ValueError):
            self.ns.register("x", "")

    def test_unregister(self):
        self.ns.unregister("example.com")
        with self.assertRaises(NameNotFoundError):
            self.ns.resolve("example.com")

    def test_concurrent_registration(self):
        def work(i):
            self.ns.register(f"host{i}", f"10.0.0.{i % 250}")
        threads = [threading.Thread(target=work, args=(i,)) for i in range(200)]
        [t.start() for t in threads]; [t.join() for t in threads]
        self.assertEqual(len(self.ns.list_all()), 202)


class TestDirectoryService(unittest.TestCase):
    def setUp(self):
        self.ds = DirectoryService()
        self.ds.register("john_doe", email="john@example.com", role="admin")
        self.ds.register("alice_smith", email="alice@company.com", role="staff")

    def test_search(self):
        self.assertEqual(self.ds.search("john_doe"), {"email": "john@example.com", "role": "admin"})

    def test_unknown_object(self):
        with self.assertRaises(ObjectNotFoundError):
            self.ds.search("bob")

    def test_update_keeps_other_attributes(self):
        result = self.ds.update("alice_smith", role="manager", status="active")
        self.assertEqual(result, {"email": "alice@company.com", "role": "manager", "status": "active"})

    def test_update_does_not_affect_others(self):
        self.ds.update("alice_smith", role="manager")
        self.assertEqual(self.ds.search("john_doe")["role"], "admin")

    def test_search_returns_copy(self):
        data = self.ds.search("john_doe"); data["role"] = "hacked"
        self.assertEqual(self.ds.search("john_doe")["role"], "admin")

    def test_find_by_attribute(self):
        self.assertEqual(self.ds.find_by_attribute("role", "staff"), ["alice_smith"])

    def test_duplicate_and_unknown_update(self):
        with self.assertRaises(DuplicateEntryError):
            self.ds.register("john_doe", role="x")
        with self.assertRaises(ObjectNotFoundError):
            self.ds.update("bob", role="x")

    def test_concurrent_updates(self):
        self.ds.register("counter", n=0)
        def work(i): self.ds.update("counter", **{f"k{i}": i})
        threads = [threading.Thread(target=work, args=(i,)) for i in range(100)]
        [t.start() for t in threads]; [t.join() for t in threads]
        self.assertEqual(len(self.ds.search("counter")), 101)   # n + 100 keys, none lost


class TestLectureInterface(unittest.TestCase):
    def test_name_service_methods(self):
        ns = NameService()
        ns.register_name("lab-server", "10.0.0.5")
        self.assertEqual(ns.resolve_name("lab-server"), "10.0.0.5")
        self.assertEqual(ns.resolve_name("nope"), "Resource not found")
        self.assertTrue(ns.update_resource("lab-server", "10.0.0.99"))
        self.assertEqual(ns.resolve_name("lab-server"), "10.0.0.99")
        self.assertFalse(ns.update_resource("nope", "1.1.1.1"))

    def test_directory_service_methods(self):
        ds = DirectoryService()
        ds.register_object("alice", {"email": "a@c.com", "role": "staff"})
        self.assertIn("staff", ds.search_object("alice"))
        self.assertEqual(ds.search_object("bob"), "bob -> Object not found")
        self.assertTrue(ds.update_object("alice", {"role": "manager"}))
        self.assertEqual(ds.search("alice"), {"email": "a@c.com", "role": "manager"})
        self.assertFalse(ds.update_object("bob", {"role": "x"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
