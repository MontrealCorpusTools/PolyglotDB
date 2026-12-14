"""Default sonority classes of symbols in (the case-insensitive version of) ARPABET."""

from collections.abc import Mapping
from types import MappingProxyType

from typing_extensions import override

from polyglotdb.syllabification.sonority.dispersion import DISPERSION_ENGLISH
from polyglotdb.syllabification.sonority.ipa import IpaToSonority
from polyglotdb.syllabification.sonority.sonority_class import SonorityClass
from polyglotdb.syllabification.sonority.sonority_syllabifier import SonoritySyllabifier
from polyglotdb.types import Word

ARPABET_TO_IPA: Mapping[str, str] = MappingProxyType(
    {
        # Vowels
        "AA": "ɑ",  # Wikipedia gives ɑ ~ ɒ
        "AE": "æ",
        "AH": "ʌ",
        "AO": "ɔ",
        "AW": "aʊ",
        "AX": "ə",
        "AXR": "ɚ",
        "AY": "aɪ",
        "EH": "ɛ",
        "ER": "ɝ",
        "EY": "eɪ",
        "IH": "ɪ",
        "IX": "ɨ",
        "IY": "i",
        "OW": "oʊ",
        "OY": "ɔɪ",
        "UH": "ʊ",
        "UW": "u",
        "UX": "ʉ",
        # Consonants
        "B": "b",
        "CH": "tʃ",
        "D": "d",
        "DH": "ð",
        "DX": "ɾ",
        "EL": "l",  # l̩
        "EM": "m",  # m̩
        "EN": "n",  # n̩
        "F": "f",
        "G": "ɡ",
        "H": "h",  # no default class: ambiguous laryngeal
        "HH": "h",  # no default class: ambiguous laryngeal
        "JH": "dʒ",
        "K": "k",
        "L": "l",
        "M": "m",
        "N": "n",
        "NG": "ŋ",
        # Wikipedia lists NX both as a variant of NG and as the TIMIT nasal flap; CMUdict
        # uses NG, so NX is taken in its TIMIT sense here
        "NX": "ɾ̃",  # no default class: nasalization diacritic
        "P": "p",
        "Q": "ʔ",  # no default class: ambiguous laryngeal
        "R": "ɹ",
        "S": "s",
        "SH": "ʃ",
        "T": "t",
        "TH": "θ",
        "V": "v",
        "W": "w",
        "WH": "ʍ",
        "Y": "j",
        "Z": "z",
        "ZH": "ʒ",
        # TIMIT additions
        "AX-H": "ə",  # ə̥
        "BCL": "b",  # b̚
        "DCL": "d",  # d̚
        "ENG": "ŋ",  # ŋ̍
        "GCL": "ɡ",  # ɡ̚
        "HV": "ɦ",  # no default class: ambiguous laryngeal
        "KCL": "k",  # k̚
        "PCL": "p",  # p̚
        "TCL": "t",  # t̚
    }
)
"""IPA equivalent of each ARPABET symbol. Follows https://en.wikipedia.org/wiki/ARPABET.

The fact that AXR is mapped to ɚ instead of /ɹ̩/ implies that it is assigned
`SonorityClass.VOCOID` rather than `SonorityClass.LIQUID`.

Some symbols (e.g., EL, BCL) are mapped to the base IPA symbols without diacritics if
the diacritics do not affect the class to which they are assigned. Note that syllabicity
is considered separately. In these cases, the original symbol is denoted in the trailing
comment.
"""

SYLLABIC_SYMBOLS: frozenset[str] = frozenset(
    {
        # Vowels
        "AA", "AE", "AH", "AO", "AW", "AX", "AXR", "AY", "EH", "ER", "EY", "IH", "IX",
        "IY", "OW", "OY", "UH", "UW", "UX", "AX-H",
        # Syllabic consonants
        "EL", "EM", "EN", "ENG",
    }
)  # fmt: skip

ENGLISH_OVERRIDES: Mapping[str, SonorityClass] = MappingProxyType(
    {
        "H": SonorityClass.OBSTRUENT,
        "HH": SonorityClass.OBSTRUENT,
        "HV": SonorityClass.OBSTRUENT,
        "Q": SonorityClass.OBSTRUENT,
        "NX": SonorityClass.NASAL,
    }
)
"""Sonority classes for the ARPABET symbols that have no default class in the IPA mapping."""


def _normalize(symbol: str) -> str:
    return symbol.upper().rstrip("0123456789")


def _normalize_keys(overrides: Mapping[str, SonorityClass]) -> dict[str, SonorityClass]:
    normalized: dict[str, SonorityClass] = {}
    for symbol, cls in overrides.items():
        key = _normalize(symbol)
        if key in normalized:
            raise ValueError(f"Duplicate overrides for normalized ARPABET symbol {key!r}")
        normalized[key] = cls
    return normalized


def arpabet_to_ipa(symbol: str) -> str:
    """Return the IPA equivalent of an ARPABET symbol.

    Raises
    ------
    ValueError
        If the symbol is not in `ARPABET_TO_IPA`.
    """
    key = _normalize(symbol)
    if key not in ARPABET_TO_IPA:
        raise ValueError(f"Unknown ARPABET symbol {symbol!r}")
    return ARPABET_TO_IPA[key]


def is_syllabic(symbol: str) -> bool:
    """Return whether an (case-insensitive) ARPABET symbol is syllabic.

    Stress and auxiliary symbols are ignored. See `SYLLABIC_SYMBOLS`.

    Raises
    ------
    ValueError
        If the symbol is not in `ARPABET_TO_IPA`.
    """
    key = _normalize(symbol)
    if key not in ARPABET_TO_IPA:
        raise ValueError(f"Unknown ARPABET symbol {symbol!r}")
    return key in SYLLABIC_SYMBOLS


def to_syllabicity(word: Word) -> list[bool]:
    """Return whether each ARPABET symbol of a word is syllabic.

    Can be passed as `to_syllabicity` to `SonoritySyllabifier`.

    Raises
    ------
    ValueError
        If a symbol is not in `ARPABET_TO_IPA`.
    """
    return [is_syllabic(symbol) for symbol in word]


class ArpabetToSonority:
    """Callable that returns the Clements (1990) sonority class of each (case-insensitive)
    ARPABET symbol of a word.

    Can be passed as `to_sonority` to `SonoritySyllabifier`. With the exception of
    explicitly provided overrides, each ARPABET symbol is converted to IPA (see
    `ARPABET_TO_IPA`), and its sonority class is then looked up through
    `IpaToSonority`. Stress and auxiliary symbols are ignored.

    Some symbols map to IPA segments that have no default class (segments
    with diacritics, and laryngeals; see `ipa.py`); they need an override.

    Parameters
    ----------
    overrides : Mapping[str, SonorityClass], optional
        Classes that take precedence over the defaults. `ENGLISH_OVERRIDES` covers
        every symbol with no default class.

    Raises
    ------
    ValueError
        If two keys of `overrides` normalize to the same symbol.
    """

    overrides: Mapping[str, SonorityClass]
    """The overrides, keyed by normalized symbol."""

    _ipa_to_sonority: IpaToSonority

    def __init__(self, overrides: Mapping[str, SonorityClass] | None = None):
        self.overrides = MappingProxyType(_normalize_keys(overrides) if overrides else {})
        self._ipa_to_sonority = IpaToSonority()

    def __call__(self, word: Word) -> list[SonorityClass]:
        """Return the sonority class of each symbol of a word.

        Raises
        ------
        ValueError
            If a symbol is not overridden and is unknown or has no default class.
        """
        return [self._get_sonority_class(symbol) for symbol in word]

    def _get_sonority_class(self, symbol: str) -> SonorityClass:
        key = _normalize(symbol)
        if key in self.overrides:
            return self.overrides[key]

        ipa_symbol = arpabet_to_ipa(symbol)
        try:
            return self._ipa_to_sonority([ipa_symbol])[0]
        except ValueError as e:
            raise ValueError(
                (
                    f"ARPABET symbol {symbol!r} (IPA {ipa_symbol!r}) has no default sonority class; "
                    "provide one through `overrides`"
                )
            ) from e

    @override
    def __repr__(self) -> str:
        return f"{type(self).__name__}({dict(self.overrides)!r})"


class ArpabetSonoritySyllabifier(SonoritySyllabifier):
    """Convenient subclass for :class:`SonoritySyllabifier` configured for ARPABET.

    Syllabicity is read from the symbols (see `SYLLABIC_SYMBOLS`), and
    sonority classes come from `ArpabetToSonority` with `ENGLISH_OVERRIDES`.

    Dispersion limits use the English default (see `DISPERSION_ENGLISH` in `dispersion.py`).
    """

    def __init__(self):
        super().__init__(
            to_syllabicity,
            ArpabetToSonority(ENGLISH_OVERRIDES),
            DISPERSION_ENGLISH,
        )
