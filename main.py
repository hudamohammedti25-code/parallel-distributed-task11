"""Demonstration of the Name Service and Directory Service with the assignment data."""
from services import NameService, DirectoryService, NameNotFoundError, ObjectNotFoundError, DuplicateEntryError


def main():
    print("=== NAME SERVICE ===")
    ns = NameService()
    ns.register("example.com", "192.168.1.1")
    ns.register("lab-server", "10.0.0.5")
    ns.register("backup-storage", "/mnt/backup-01")
    print("Registered:", ns.list_all())

    for name in ["example.com", "lab-server", "backup-storage"]:
        print(f"Resolve {name:<15} -> {ns.resolve(name)}")

    try:                                                   # name that does not exist
        ns.resolve("unknown-host")
    except NameNotFoundError as error:
        print("Resolve unknown-host   -> ERROR:", error)

    try:                                                   # duplicate registration
        ns.register("lab-server", "10.9.9.9")
    except DuplicateEntryError as error:
        print("Register duplicate     -> ERROR:", error)

    old = ns.update("lab-server", "10.0.0.99")             # dynamic update of a location
    print(f"Update lab-server: {old} -> {ns.resolve('lab-server')}")

    print("\n=== DIRECTORY SERVICE ===")
    ds = DirectoryService()
    ds.register("john_doe", email="john@example.com", role="admin")
    ds.register("alice_smith", email="alice@company.com", role="staff")
    print("Search john_doe    :", ds.search("john_doe"))
    print("Search alice_smith :", ds.search("alice_smith"))

    try:
        ds.search("bob")
    except ObjectNotFoundError as error:
        print("Search bob         -> ERROR:", error)

    print("Update alice_smith role -> manager, add status=active")
    print("After update       :", ds.update("alice_smith", role="manager", status="active"))
    print("Find role=admin    :", ds.find_by_attribute("role", "admin"))
    print("john_doe unchanged :", ds.search("john_doe"))


if __name__ == "__main__":
    main()
