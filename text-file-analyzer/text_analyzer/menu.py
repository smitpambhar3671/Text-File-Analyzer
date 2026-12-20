"""MenuApp: the interactive menu that connects every option."""
import textwrap

from .exceptions import AnalyzerError, BackupError, InvalidChoiceError
from .files import FileManager


class MenuApp:
    TITLE = "===== TEXT FILE ANALYZER ====="
    ITEMS = (("1", "Display file"), ("2", "Backup file"), ("3", "File statistics"),
             ("4", "Unique words"), ("5", "Word frequency"), ("6", "Search a word"),
             ("7", "Extract email IDs"), ("8", "Save report"), ("0", "Exit"))

    def __init__(self):
        self.files = FileManager()
        self.doc = None
        self.handlers = {"1": self.display, "2": self.backup, "3": self.statistics,
                         "4": self.unique, "5": self.frequency, "6": self.search,
                         "7": self.emails, "8": self.report}

    @staticmethod
    def ask(prompt):
        print(prompt)
        return input(">> ").strip()

    # ---------- start-up ----------
    def open_document(self):
        prompt = "Enter file name:"
        while True:
            name = self.ask(prompt)
            if name.lower() == "q":
                raise SystemExit("Goodbye.")
            try:
                return self.files.read(name)
            except AnalyzerError as err:
                print("Error:", err)
            prompt = "Enter file name (or q to quit):"

    # ---------- menu actions ----------
    def display(self):
        print(f"\n--- {self.doc.path} ---")
        print(self.doc.content.rstrip("\n"))
        print("--- end of file ---")

    def backup(self):
        dest = self.ask("Enter backup file name:")
        try:
            if self.files.backup_exists(dest) and not self.files._same(self.doc.path, dest):
                if self.ask(f"'{dest}' already exists. Overwrite it? (y/n):").lower() != "y":
                    print("Backup cancelled.")
                    return
                self.files.backup(self.doc.path, dest, overwrite=True)
            else:
                self.files.backup(self.doc.path, dest)
            print(f"Backup saved as '{dest}'.")
        except BackupError as err:
            print("Backup failed:", err)

    def statistics(self):
        print(f"Lines      : {self.doc.line_count}")
        print(f"Words      : {self.doc.word_count}")
        print(f"Characters : {self.doc.character_count}")

    def unique(self):
        print(textwrap.fill(", ".join(self.doc.unique_words), width=78))
        print(f"({len(self.doc.unique_words)} unique words)")

    def frequency(self):
        print(f"{'Word':<20}Count")
        for word in self.doc.unique_words:
            print(f"{word:<20}{self.doc.frequency[word]}")
        print("\nTop 5 most frequent words:")
        for rank, (word, count) in enumerate(self.doc.most_common(5), 1):
            print(f"{rank}. {word} - {count}")

    def search(self):
        word = self.doc.clean_word(self.ask("Enter word:"))
        if not word:
            print("Please enter a valid word.")
            return
        n = self.doc.occurrences(word)
        print(f"'{word}' occurs {n} {'time' if n == 1 else 'times'}.")

    def emails(self):
        print("\n".join(self.doc.emails) if self.doc.emails else "No email IDs found.")

    def report(self):
        try:
            print(f"Report saved as '{self.files.save_report(self.doc)}'.")
        except BackupError as err:
            print(err)

    # ---------- main loop ----------
    def parse_choice(self, raw):
        if raw == "0" or raw in self.handlers:
            return raw
        raise InvalidChoiceError("Invalid choice. Please enter a number from 0 to 8.")

    def run(self):
        self.doc = self.open_document()
        while True:
            print("\n" + self.TITLE)
            for key, label in self.ITEMS:
                print(f"{key}. {label}")
            try:
                choice = self.parse_choice(self.ask("Enter your choice:"))
            except InvalidChoiceError as err:
                print(err)
                continue
            except (EOFError, KeyboardInterrupt):
                choice = "0"
            if choice == "0":
                print("Thank you for using Text File Analyzer.")
                return
            self.handlers[choice]()
