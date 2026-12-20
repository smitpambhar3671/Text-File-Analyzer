"""TextDocument: all word cleaning, counting and email extraction (user-defined module)."""
import re
import string
from collections import Counter
from functools import cached_property


class TextDocument:
    EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    PUNCTUATION = string.punctuation + "\u201c\u201d\u2018\u2019\u2014\u2013\u2026\u00ab\u00bb"

    def __init__(self, path, content):
        self.path = path
        self.content = content

    # ---------- helpers ----------
    @classmethod
    def clean_word(cls, token):
        """Lower-case and strip punctuation around a word."""
        return token.strip(cls.PUNCTUATION).lower()

    # ---------- basic counts ----------
    @property
    def line_count(self):
        return len(self.content.splitlines())

    @property
    def character_count(self):
        return len(self.content)            # letters + spaces + punctuation + newlines

    @cached_property
    def emails(self):
        """Unique email IDs in order of first appearance (list)."""
        return list(dict.fromkeys(self.EMAIL_RE.findall(self.content)))

    @cached_property
    def words(self):
        """Words after removing emails, ignoring case and surrounding punctuation (list)."""
        text = self.EMAIL_RE.sub(" ", self.content)
        cleaned = (self.clean_word(token) for token in text.split())
        return [word for word in cleaned if word]

    @property
    def word_count(self):
        return len(self.words)

    # ---------- derived data ----------
    @cached_property
    def frequency(self):
        """dictionary {word: count}"""
        return dict(Counter(self.words))

    @cached_property
    def unique_words(self):
        return sorted(self.frequency)

    def most_common(self, n=5):
        """(word, count) tuples, highest count first, ties alphabetical."""
        return sorted(self.frequency.items(), key=lambda item: (-item[1], item[0]))[:n]

    def occurrences(self, word):
        return self.frequency.get(self.clean_word(word), 0)
