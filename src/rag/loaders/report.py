"""What a loader tells the ingest run while it reads a source.

The difference that matters is log() against problem(): a problem means part of the source could
not be read, so a page that is missing from this run may still exist. The ingest run then keeps
every page it already has instead of deleting the ones it did not see.
"""


class Report:
    """Default: print (command line). The admin panel's jobs subclass it."""

    def __init__(self):
        self.problems: list[str] = []

    def log(self, message: str) -> None:
        print(message, flush=True)

    def problem(self, message: str) -> None:
        self.problems.append(message)
        self.log(f"PROBLEM {message}")

    def progress(self, done: int, total: int | None = None) -> None:
        pass
