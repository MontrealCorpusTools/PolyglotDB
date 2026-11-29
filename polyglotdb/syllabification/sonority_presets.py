"""Preset configurations of `SonoritySyllabifier`.

A preset gives the arguments of `SonoritySyllabifier` as a `SonorityConfig`. It is
either a constant, or a function whose parameters let the user supply the arguments
that the preset leaves open. Each preset is named by a member of `SonorityPreset`,
through which `SonoritySyllabifier.from_preset` finds it.
"""

from collections.abc import Callable, Mapping, Sequence
from enum import StrEnum
from typing import Any, NamedTuple, Self, assert_never

from typing_extensions import override

from polyglotdb.syllabification import sonority_arpabet
from polyglotdb.syllabification.dispersion import DemisyllableLimits, PeakLimits
from polyglotdb.syllabification.sonority import SonorityClass
from polyglotdb.types import Word


class SonorityConfig(NamedTuple):
    """Arguments of `SonoritySyllabifier`, as given by a preset.

    The fields are in the order of the parameters of `SonoritySyllabifier`, so that a
    configuration can be unpacked into it: ``SonoritySyllabifier(*config)``.
    """

    to_syllabicity: Callable[[Word], Sequence[bool]]
    to_sonority: Callable[[Word], Sequence[SonorityClass]]
    dispersion_limits: Mapping[SonorityClass, PeakLimits] | None = None


ENGLISH_ARPABET = SonorityConfig(
    to_syllabicity=sonority_arpabet.to_syllabicity,
    to_sonority=sonority_arpabet.ArpabetSonority(sonority_arpabet.ENGLISH_OVERRIDES),
    dispersion_limits={
        SonorityClass.VOCOID: PeakLimits(
            initial=DemisyllableLimits(3, (4, 2)),  # OLV, OGV
            final=DemisyllableLimits(4, (4, 4, 2)),  # VO; VLO; VLNO
        ),
        SonorityClass.LIQUID: PeakLimits(
            initial=DemisyllableLimits(2, (2,)),  # NL̩
            final=DemisyllableLimits(2, (3,)),  # L̩O
        ),
        SonorityClass.NASAL: PeakLimits(
            initial=DemisyllableLimits(2, (1,)),  # ON̩ only
            final=DemisyllableLimits(2, (2,)),  # N̩O
        ),
    },
)
"""Configuration for English transcribed in ARPABET, such as CMUdict or TIMIT.

Syllabicity is read from the symbols (see `sonority_arpabet.SYLLABIC_SYMBOLS`), and
sonority classes come from `sonority_arpabet.ArpabetSonority` with
`sonority_arpabet.ENGLISH_OVERRIDES`.
"""


def _constant(
    preset: "SonorityPreset", config: SonorityConfig, kwargs: dict[str, Any]
) -> SonorityConfig:
    """Return a constant preset, checking that it was given no parameters."""
    if kwargs:
        raise TypeError(f"Preset {preset.value!r} takes no parameters, got {', '.join(kwargs)}")
    return config


class SonorityPreset(StrEnum):
    """Names of the presets accepted by `SonoritySyllabifier.from_preset`.

    Each member is also a string, and a preset can be given by its value in any case,
    e.g., ``"english_arpabet"`` or ``"ENGLISH_ARPABET"``.
    """

    ENGLISH_ARPABET = "english_arpabet"
    """See the module-level `ENGLISH_ARPABET`."""

    def build(self, **kwargs: Any) -> SonorityConfig:
        """Return the configuration of this preset.

        Parameters
        ----------
        **kwargs
            Parameters of the preset, if it is a function.

        Raises
        ------
        TypeError
            If `kwargs` do not match the parameters of the preset.
        """
        match self:
            case SonorityPreset.ENGLISH_ARPABET:
                return _constant(self, ENGLISH_ARPABET, kwargs)
            case _:
                assert_never(self)

    @classmethod
    @override
    def _missing_(cls, value: object) -> Self:
        if isinstance(value, str):
            for member in cls:
                if member.value == value.lower():
                    return member
        options = ", ".join(repr(member.value) for member in cls)
        raise ValueError(f"Unknown preset {value!r}; expected one of {options}")
