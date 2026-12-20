"""FileManager: reading, backing up and saving reports. The original file is never written to."""
import os
import shutil
from datetime import datetime

from .document import TextDocument
from .exceptions import BackupError, EmptyFileError, FileProblem


class FileManager:
    # ---------- read ----------
    def read(self, path):
        """Return a TextDocument or raise FileProblem / EmptyFileError with a friendly message."""
        if not path.strip():
            raise FileProblem("No file name was entered.")
        try:
            with open(path, "r", encoding="utf-8-sig") as handle:
                content = handle.read()
        except FileNotFoundError:
            raise FileProblem(f"File '{path}' was not found.")
        except IsADirectoryError:
            raise FileProblem(f"'{path}' is a folder, not a file.")
        except PermissionError:
            raise FileProblem(f"No permission to read '{path}'.")
        except UnicodeDecodeError:
            raise FileProblem("This is not a plain UTF-8 text file.")
        except OSError as err:
            raise FileProblem(str(err))
        if not content.strip():
            raise EmptyFileError(f"'{path}' is empty.")
        return TextDocument(path, content)

    # ---------- backup ----------
    @staticmethod
    def _same(a, b):
        return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))

    def backup_exists(self, destination):
        return os.path.exists(destination)

    def backup(self, source, destination, overwrite=False):
        if not destination.strip():
            raise BackupError("Backup file name cannot be empty.")
        if self._same(source, destination):
            raise BackupError("The backup name must be different from the original file name.")
        if os.path.exists(destination) and not overwrite:
            raise BackupError(f"'{destination}' already exists.")
        try:
            shutil.copy2(source, destination)
        except OSError as err:
            raise BackupError(str(err))
        return destination

    # ---------- report ----------
    def report_text(self, doc, when):
        out = ["TEXT FILE ANALYZER - REPORT", "=" * 40,
               "Generated on : " + when.strftime("%d-%m-%Y %H:%M:%S"),
               "Source file  : " + doc.path, "", "FILE STATISTICS",
               f"Lines      : {doc.line_count}", f"Words      : {doc.word_count}",
               f"Characters : {doc.character_count}", "",
               f"UNIQUE WORDS ({len(doc.unique_words)})", ", ".join(doc.unique_words), "",
               "WORD FREQUENCY"]
        out += [f"{w:<20}{doc.frequency[w]}" for w in doc.unique_words]
        out += ["", "TOP 5 MOST FREQUENT WORDS"]
        out += [f"{i}. {w} ({c})" for i, (w, c) in enumerate(doc.most_common(), 1)]
        out += ["", f"EMAIL IDS ({len(doc.emails)})"] + (doc.emails or ["None found"])
        return "\n".join(out) + "\n"

    def save_report(self, doc):
        when = datetime.now()
        stamp = when.strftime("%Y%m%d_%H%M%S")
        name, n = f"report_{stamp}.txt", 1
        while os.path.exists(name):
            name, n = f"report_{stamp}_{n}.txt", n + 1
        try:
            with open(name, "w", encoding="utf-8") as handle:
                handle.write(self.report_text(doc, when))
        except OSError as err:
            raise BackupError(f"Could not save the report: {err}")
        return name
