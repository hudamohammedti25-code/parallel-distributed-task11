"""Demonstration with the assignment data, using the method names of the lecture examples."""
from services import NameService, DirectoryService, NameNotFoundError, DuplicateEntryError


def main():
    print("=== NAME SERVICE ===")
    ns = NameService()
    ns.register_name("example.com", "192.168.1.1")
    ns.register_name("lab-server", "10.0.0.5")
    ns.register_name("backup-storage", "/mnt/backup-01")

    print()
    for name in ["example.com", "lab-server", "backup-storage", "unknown-host"]:
        print(f"resolve_name({name!r}) -> {ns.resolve_name(name)}")

    try:                                                   # strict interface raises an exception
        ns.resolve("unknown-host")
    except NameNotFoundError as error:
        print("resolve('unknown-host') raised NameNotFoundError:", error)
    try:                                                   # duplicate registration is refused
        ns.register_name("lab-server", "10.9.9.9")
    except DuplicateEntryError as error:
        print("Duplicate registration refused:", error)

    print("\n-- Dynamic update of a location --")
    ns.update_resource("lab-server", "10.0.0.99")
    print("resolve_name('lab-server') ->", ns.resolve_name("lab-server"))
    ns.update_resource("no-such-server", "10.0.0.1")

    print("\n=== DIRECTORY SERVICE ===")
    ds = DirectoryService()
    ds.register_object("john_doe", {"email": "john@example.com", "role": "admin"})
    ds.register_object("alice_smith", {"email": "alice@company.com", "role": "staff"})

    print()
    for user in ["john_doe", "alice_smith", "unknown_user"]:
        print(ds.search_object(user))

    print("\n-- Dynamic update of attributes --")
    ds.update_object("alice_smith", {"role": "manager", "status": "active"})
    ds.update_object("unknown_user", {"role": "x"})
    print(ds.search_object("alice_smith"))
    print(ds.search_object("john_doe"), "(unchanged)")
    print("find_by_attribute('role', 'admin') ->", ds.find_by_attribute("role", "admin"))


if __name__ == "__main__":
    main()
