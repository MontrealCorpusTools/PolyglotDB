import csv
from itertools import islice
from pathlib import Path

from polyglotdb.syllabification.sonority_syllabifier import SonoritySyllabifier
from polyglotdb.types import Syllable, Word

HERE = Path(__file__).resolve().parent

CMU_CSV_PATH = HERE / "cmudict_syllabified.csv"
OUTPUT_PATH = HERE / "cmudict_benchmark.csv"


def read_cmu():
    with open(CMU_CSV_PATH, "r") as f:
        reader = csv.reader(f)
        for row in islice(reader, 1, None):
            yield row


# def extract_syllables(s: str) -> list[Syllable]:
#     """Extract syllable information from string formatted with Kyle Gorman's pprint.
#
#     Note that constituents are kept exactly as Gorman's syllabifier assigns them,
#     so a nucleus can span more than one phone, e.g., a ``Y`` before the vowel
#     (``R-EH1-S.K-Y UW0-``) or an ``R`` after it (``F-AO1 R-M.Y-AH0-.L-AH0-``).
#     """
#     syllables: list[Syllable] = []
#     if not s:
#         return syllables
#     start = 0
#     for syllable in s.split("."):
#         onset, nucleus, coda = (part.split() for part in syllable.split("-"))
#         onset_end = start + len(onset)
#         nucleus_end = onset_end + len(nucleus)
#         coda_end = nucleus_end + len(coda)
#         syllables.append(
#             Syllable(
#                 onset=(start, onset_end),
#                 nucleus=(onset_end, nucleus_end),
#                 coda=(nucleus_end, coda_end),
#             )
#         )
#         start = coda_end
#     return syllables


def syl_to_str(word: Word, syllables: list[Syllable]) -> str:
    """Convert a word and its syllables to its string representation.

    Since the syllabifier may leave certain segments unsyllabified, this
    representation uses "()" rather than "." to delimit each syllable and "-"
    within each syllable to denote onset/nucleus/coda boundaries.

    Examples
    --------
    Adjacent syllables have nothing between them, and an empty constituent leaves
    its "-" delimiters in place:

    >>> from polyglotdb.types import Syllable
    >>> syl_to_str(
    ...     "M IH1 N S T R AH0 L".split(),
    ...     [Syllable((0, 1), (1, 2), (2, 3)), Syllable((3, 6), (6, 7), (7, 8))],
    ... )
    '(M-IH1-N)(S T R-AH0-L)'
    >>> syl_to_str("S K AY1".split(), [Syllable((1, 2), (2, 3), (3, 3))])
    'S (K-AY1-)'
    """
    parts: list[str] = []
    end = 0
    for syllable in syllables:
        start = syllable.onset[0]
        if start > end:
            parts.append(" " + " ".join(word[end:start]) + " ")
        parts.append("(" + "-".join(" ".join(word[a:b]) for a, b in syllable) + ")")
        end = syllable.coda[1]
    if end < len(word):
        parts.append(" " + " ".join(word[end:]))
    return "".join(parts).strip()


def pprint_to_str(original: str) -> str:
    """Convert from Kyle Gorman's pprint format to the representation defined in `syl_to_str`."""
    return "(" + original.replace(".", ")(") + ")"


def main():
    syllabifier = SonoritySyllabifier.from_preset("english_arpabet")
    n_match = 0
    n_total = 0
    with open(OUTPUT_PATH, "w") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["word", "pronunciation", "gorman", "clements", "match"])
        for row in read_cmu():
            word: Word = row[1].split()
            syllables = syllabifier.syllabify(word)
            str_gorman = pprint_to_str(row[2])
            str_clements = syl_to_str(word, syllables)
            if str_clements == str_gorman:
                n_match += 1
            writer.writerow([row[0], row[1], str_gorman, str_clements, str_clements == str_gorman])
            n_total += 1

    print(f"Match rate: {n_match / n_total:.2%}")


if __name__ == "__main__":
    main()
