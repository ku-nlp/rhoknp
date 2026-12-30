from typing import Any

import pytest

from rhoknp.props import SemanticsDict
from rhoknp.units import Morpheme

CASES = [
    {
        "sstring": '"代表表記:天気/てんき カテゴリ:抽象物"',
        "dict_": {"代表表記": "天気/てんき", "カテゴリ": "抽象物"},
    },
    {
        "sstring": '"代表表記:新/しん 内容語 NE:ORGANIZATION:head"',
        "dict_": {"代表表記": "新/しん", "内容語": True, "NE": "ORGANIZATION:head"},
    },
    {
        "sstring": "NIL",
        "dict_": {},
    },
]


@pytest.mark.parametrize("case", CASES)
def test_from_fstring(case: dict[str, Any]) -> None:
    semantics = SemanticsDict.from_sstring(case["sstring"])
    assert dict(semantics) == case["dict_"]


@pytest.mark.parametrize("case", CASES)
def test_to_fstring(case: dict[str, Any]) -> None:
    semantics = SemanticsDict(case["dict_"], is_nil=True)
    assert semantics.to_sstring() == case["sstring"]


def test_false() -> None:
    assert SemanticsDict._item_to_sstring("sem", False) == ""


def test_to_sstring_skips_false_values() -> None:
    assert SemanticsDict({"sem": False}).to_sstring() == ""
    assert SemanticsDict({"sem": False}, is_nil=True).to_sstring() == "NIL"
    assert SemanticsDict({"a": "1", "b": False, "c": "2"}).to_sstring() == '"a:1 c:2"'


def test_morpheme_serialization_omits_empty_semantics() -> None:
    morpheme = Morpheme.from_jumanpp("今日 きょう 今日 名詞 6 時相名詞 10 * 0 * 0 NIL")
    morpheme.semantics = SemanticsDict({"sem": False})
    assert morpheme.to_jumanpp() == "今日 きょう 今日 名詞 6 時相名詞 10 * 0 * 0\n"
    assert morpheme.to_knp() == "今日 きょう 今日 名詞 6 時相名詞 10 * 0 * 0\n"


def test_empty_dict() -> None:
    semantics = SemanticsDict({})
    assert semantics.to_sstring() == ""


def test_void() -> None:
    semantics = SemanticsDict()
    assert semantics.to_sstring() == ""


def test_empty_string() -> None:
    semantics = SemanticsDict.from_sstring("")
    assert semantics.to_sstring() == ""


def test_modification() -> None:
    features = SemanticsDict.from_sstring('"代表表記:天気/てんき カテゴリ:抽象物"')
    assert features.to_sstring() == '"代表表記:天気/てんき カテゴリ:抽象物"'
    # Update
    features["代表表記"] = "転機/てんき"
    assert features.to_sstring() == '"代表表記:転機/てんき カテゴリ:抽象物"'
    # Insert
    features["内容語"] = True
    assert features.to_sstring() == '"代表表記:転機/てんき カテゴリ:抽象物 内容語"'
    # Delete
    del features["カテゴリ"]
    assert features.to_sstring() == '"代表表記:転機/てんき 内容語"'
