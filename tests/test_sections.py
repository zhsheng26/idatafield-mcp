from idatafield_mcp.analysis import SECTION_KEYS, normalize_sections


def test_sections_default_all():
    assert normalize_sections(None) == SECTION_KEYS


def test_sections_forces_overview():
    assert normalize_sections("pricing,trend") == ["overview", "pricing", "trend"]
    assert normalize_sections("supply，providers") == ["overview", "supply", "providers"]


def test_sections_invalid():
    assert normalize_sections("bogus") == ["overview"]
