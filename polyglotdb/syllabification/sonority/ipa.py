"""Default sonority classes and syllabicity of IPA segments."""

import unicodedata
from collections.abc import Iterable, Mapping
from types import MappingProxyType
from typing import NamedTuple, TypeVar

from polyglotdb.syllabification.sonority.dispersion import PeakLimits
from polyglotdb.syllabification.sonority.sonority_class import SonorityClass
from polyglotdb.syllabification.sonority.sonority_syllabifier import SonoritySyllabifier
from polyglotdb.types import Word

# Changing this would break the special rule for diphthongs below
_NORMAL_FORM = "NFC"

# Syllabic diacritics, below ("n̩") and above for letters with descenders ("ŋ̍")
_SYLLABIC_MARKS = frozenset({"\u0329", "\u030d"})

# Non-syllabic diacritics, below ("i̯") and above for letters with descenders
_NON_SYLLABIC_MARKS = frozenset({"\u032f", "\u0311"})

_SYLLABICITY_MARKS = _SYLLABIC_MARKS | _NON_SYLLABIC_MARKS

_V = TypeVar("_V")


def _normalize(segment: str) -> str:
    return unicodedata.normalize(_NORMAL_FORM, segment)


def _normalize_keys(pairs: Iterable[tuple[str, _V]]) -> dict[str, _V]:
    """Build a mapping keyed by normalized segments, rejecting duplicate segments."""
    normalized: dict[str, _V] = {}
    for segment, value in pairs:
        key = _normalize(segment)
        if key in normalized:
            raise ValueError(f"Duplicate entries for normalized segment {key!r}")
        normalized[key] = value
    return normalized


# fmt: off
_VOWELS = (
    "i", "y", "ɨ", "ʉ", "ɯ", "u", "ɪ", "ʏ", "ʊ", "ᵻ", "ᵿ",
    "e", "ø", "ɘ", "ɵ", "ɤ", "o", "ə", "ɛ", "œ", "ɜ", "ɞ", "ʌ", "ɔ",
    "æ", "ɐ", "a", "ɶ", "ä", "ɑ", "ɒ", "ɚ", "ɝ",
)


_DEFAULT_SEGMENTS: dict[SonorityClass, tuple[str, ...]] = {
    SonorityClass.OBSTRUENT: (
        # Plosives
        "p", "b", "t", "d", "ʈ", "ɖ", "c", "ɟ", "k", "g", "ɡ", "q", "ɢ", "ʡ",
        # Implosives
        "ɓ", "ɗ", "ᶑ", "ʄ", "ɠ", "ʛ",
        # Clicks
        "ʘ", "ǀ", "ǃ", "ǂ", "ǁ",
        # Fricatives ([ʁ] is listed as a fricative here; override it for languages
        # where it patterns as a liquid)
        "ɸ", "β", "f", "v", "θ", "ð", "s", "z", "ʃ", "ʒ", "ʂ", "ʐ", "ç", "ʝ",
        "x", "ɣ", "χ", "ʁ", "ħ", "ʕ", "ʜ", "ʢ", "ɕ", "ʑ", "ɧ",
        # Lateral fricatives
        "ɬ", "ɮ", "ꞎ",
        # Affricates
        "p͡f", "b͡v", "t͡θ", "d͡ð", "t͡s", "d͡z", "t͡ʃ", "d͡ʒ", "ʈ͡ʂ", "ɖ͡ʐ",
        "t͡ɕ", "d͡ʑ", "c͡ç", "ɟ͡ʝ", "k͡x", "q͡χ", "t͡ɬ", "d͡ɮ",
        # Affricates without a tie bar
        "pf", "bv", "tθ", "dð", "ts", "dz", "tʃ", "dʒ", "ʈʂ", "ɖʐ",
        "tɕ", "dʑ", "cç", "ɟʝ", "kx", "qχ", "tɬ", "dɮ",
        # Affricate ligatures (non-standard but widely used)
        "ʦ", "ʣ", "ʧ", "ʤ", "ʨ", "ʥ",
        # Doubly articulated plosives
        "k͡p", "ɡ͡b",
    ),
    SonorityClass.NASAL: (
        # [ȵ] is a common non-IPA symbol for the alveolo-palatal nasal
        "m", "ɱ", "n", "ɳ", "ɲ", "ȵ", "ŋ", "ɴ", "ŋ͡m",
    ),
    SonorityClass.LIQUID: (
        # Laterals (approximants and flap; [ɫ] is the velarized l)
        "l", "ɭ", "ʎ", "ʟ", "ɫ", "ɺ",
        # Rhotics (trills, taps/flaps, approximants)
        "r", "ɾ", "ɽ", "ɹ", "ɻ", "ʀ",
    ),
    SonorityClass.VOCOID: (
        # Glides ([ʍ] is turbulent only because it is voiceless, so it counts as an
        # approximant under Clements' definition, p. 293)
        "j", "w", "ɥ", "ɰ", "ʋ", "ʍ",
        # Vowels
        *_VOWELS,
    ),
}
# fmt: on

IPA_SONORITY_CLASSES: Mapping[str, SonorityClass] = MappingProxyType(
    _normalize_keys(
        (segment, cls) for cls, segments in _DEFAULT_SEGMENTS.items() for segment in segments
    )
)
"""Default sonority class of each IPA segment, keyed by normalized segment."""

AMBIGUOUS_SEGMENTS: frozenset[str] = frozenset(
    _normalize(segment)
    for segment in (
        # Laryngeals do not pattern uniformly across languages (Clements 1990, sec. 17.7.2)
        "h", "ɦ", "ʔ",
        # Non-lingual trills/flaps fit none of the classes under their usual definitions
        "ʙ", "ⱱ",
    )
)  # fmt: skip
"""Segments with no default sonority class; they need an explicit override."""

_VOWEL_SET_NORMALIZED: frozenset[str] = frozenset(_normalize(vowel) for vowel in _VOWELS)


class _Letter(NamedTuple):
    """A base letter of a segment and its combining marks."""

    text: str
    """The letter and its marks other than syllabicity marks, normalized."""
    syllabic: bool
    """Whether the letter carries a syllabic mark."""
    non_syllabic: bool
    """Whether the letter carries a non-syllabic mark."""


def _split_letters(segment: str) -> list[_Letter]:
    """Split a segment into letters, separating syllabic and non-syllabic marks."""
    groups: list[list[str]] = []
    # Decompose so that marks folded into precomposed letters can be found
    for char in unicodedata.normalize("NFD", segment):
        if unicodedata.combining(char) and groups:
            groups[-1].append(char)
        else:
            groups.append([char])

    return [
        _Letter(
            text=_normalize("".join(c for c in group if c not in _SYLLABICITY_MARKS)),
            syllabic=any(c in _SYLLABIC_MARKS for c in group),
            non_syllabic=any(c in _NON_SYLLABIC_MARKS for c in group),
        )
        for group in groups
    ]


def _is_vocoid_sequence(letters: list[_Letter]) -> bool:
    """Whether the letters form a vowel, glide, diphthong, triphthong, etc."""
    return bool(letters) and all(
        IPA_SONORITY_CLASSES.get(letter.text) == SonorityClass.VOCOID for letter in letters
    )


class IpaToSyllabicity:
    """Callable that returns whether each IPA symbol of a word is syllabic.

    Can be passed as `to_syllabicity` to `SonoritySyllabifier`. The segment and the
    keys of `overrides` are normalized, then the segment is resolved in this order:

    1. A segment in `overrides` takes its value there.
    2. A segment with a syllabic diacritic (U+0329 or U+030D, as in ``"n̩"``) is
       syllabic, provided that it is known once the diacritic is removed (it is in
       `overrides`, `IPA_SONORITY_CLASSES` or `AMBIGUOUS_SEGMENTS`).
    3. A vowel, or a sequence of vocoids such as a diphthong, is syllabic if at least
       one of its letters is a vowel without a non-syllabic diacritic (U+032F or
       U+0311). ``"ai̯"`` and ``"ja"`` are syllabic; ``"i̯"`` and ``"j"`` are not.
    4. Any other segment in `IPA_SONORITY_CLASSES` or `AMBIGUOUS_SEGMENTS` is not
       syllabic.

    Other diacritics are not stripped: ``"aː"`` and ``"ã"`` must be in the overrides
    to be recognized.

    Parameters
    ----------
    overrides : Mapping[str, bool], optional
        Syllabicity that takes precedence over the rules above. Required for segments
        that none of the rules recognize.

    Raises
    ------
    ValueError
        If two keys of `overrides` normalize to the same symbol.
    """

    overrides: Mapping[str, bool]

    def __init__(self, overrides: Mapping[str, bool] | None = None):
        self.overrides = MappingProxyType(_normalize_keys(overrides.items()) if overrides else {})

    def __call__(self, word: Word) -> list[bool]:
        """Return whether each symbol of a word is syllabic.

        Raises
        ------
        ValueError
            If a segment has both a syllabic and a non-syllabic diacritic, or
            if no rule recognizes it.
        """
        return [self._is_syllabic(symbol) for symbol in word]

    def _is_known(self, segment: str) -> bool:
        return (
            segment in self.overrides
            or segment in IPA_SONORITY_CLASSES
            or segment in AMBIGUOUS_SEGMENTS
        )

    def _is_syllabic(self, symbol: str) -> bool:
        key = _normalize(symbol)
        if key in self.overrides:
            return self.overrides[key]

        letters = _split_letters(key)
        stripped = _normalize("".join(letter.text for letter in letters))

        if any(letter.syllabic for letter in letters):
            if any(letter.non_syllabic for letter in letters):
                raise ValueError(f"{symbol!r} has both a syllabic and a non-syllabic diacritic")
            if self._is_known(stripped):
                return True
            raise ValueError(
                (
                    f"{stripped!r} in {symbol!r} is not a known segment; "
                    "provide its syllabicity through `overrides`"
                )
            )

        if _is_vocoid_sequence(letters):
            return any(
                letter.text in _VOWEL_SET_NORMALIZED and not letter.non_syllabic
                for letter in letters
            )

        if stripped in IPA_SONORITY_CLASSES or stripped in AMBIGUOUS_SEGMENTS:
            return False

        raise ValueError(f"No syllabicity for segment {symbol!r}; provide one through `overrides`")


class IpaToSonority:
    """Callable that returns the Clements (1990) sonority class of each (case-insensitive)
    IPA symbol of a word.

    Can be passed as `to_sonority` to `SonoritySyllabifier`. The segment and the
    keys of `overrides` are normalized, then the segment is resolved in this order:

    1. A segment in `overrides` or `IPA_SONORITY_CLASSES` takes its class there,
       `overrides` first.
    2. A segment with syllabic or non-syllabic diacritics (as in ``"n̩"`` or
       ``"i̯"``) takes the class of the segment without them, looked up the same way.
    3. A sequence of vocoids, such as a diphthong (``"ai"``, ``"ai̯"``, ``"aj"``), is
       a vocoid.

    Other diacritics are not stripped: ``"tʰ"`` must be in the overrides to be
    recognized.

    Parameters
    ----------
    overrides : Mapping[str, SonorityClass], optional
        Classes that take precedence over the defaults. Required for any segment in
        `AMBIGUOUS_SEGMENTS` and for segments missing from `IPA_SONORITY_CLASSES`.

    Raises
    ------
    ValueError
        If two keys of `overrides` normalize to the same symbol.
    """

    overrides: Mapping[str, SonorityClass]

    def __init__(self, overrides: Mapping[str, SonorityClass] | None = None):
        self.overrides = MappingProxyType(_normalize_keys(overrides.items()) if overrides else {})

    def __call__(self, word: Word) -> list[SonorityClass]:
        """Return the sonority class of each symbol of a word.

        Raises
        ------
        ValueError
            If a segment has both a syllabic and a non-syllabic diacritic, or if no rule recognizes it.
        """
        return [self._get_sonority_class(symbol) for symbol in word]

    def _lookup(self, segment: str) -> SonorityClass | None:
        if segment in self.overrides:
            return self.overrides[segment]
        return IPA_SONORITY_CLASSES.get(segment)

    def _get_sonority_class(self, symbol: str) -> SonorityClass:
        key = _normalize(symbol)
        cls = self._lookup(key)
        if cls is not None:
            return cls

        letters = _split_letters(key)
        if any(letter.syllabic for letter in letters) and any(
            letter.non_syllabic for letter in letters
        ):
            raise ValueError(f"{symbol!r} has both a syllabic and a non-syllabic diacritic")

        stripped = _normalize("".join(letter.text for letter in letters))
        if stripped != key:
            cls = self._lookup(stripped)
            if cls is not None:
                return cls

        if _is_vocoid_sequence(letters):
            return SonorityClass.VOCOID

        if stripped in AMBIGUOUS_SEGMENTS:
            raise ValueError(
                f"{symbol!r} has no default sonority class; provide one through `overrides`"
            )
        raise ValueError(
            f"No sonority class for segment {symbol!r}; provide one through `overrides`"
        )


class IpaSonoritySyllabifier(SonoritySyllabifier):
    """Convenient subclass for :class:`SonoritySyllabifier` configured for IPA.

    Syllabicity is handled by the class `IpaToSyllabicity`. Sonority is handled
    by the class `IpaToSonority`.

    You may provide a set of dispersion limits appropriate for the language.
    """

    def __init__(self, dispersion_limits: Mapping[SonorityClass, PeakLimits] | None = None):
        super().__init__(
            IpaToSyllabicity(),
            IpaToSonority(),
            dispersion_limits,
        )
