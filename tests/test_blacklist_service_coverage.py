from __future__ import annotations

from pathlib import Path

import pytest

from src.services import blacklist_service


def test_load_blacklist_strips_whitespace_and_ignores_comments_and_blank_lines(tmp_path, monkeypatch):
    p = tmp_path / "common_passwords.txt"
    p.write_text(
        "\n# comment\n  password1  \n\npassword2\n   # another comment\n",
        encoding="utf-8",
    )

    monkeypatch.setattr("src.services.blacklist_service.BLACKLIST_FILE", p)
    blacklist_service._cached_blacklist.cache_clear()

    items = blacklist_service.load_blacklist()
    assert items == {"password1", "password2"}


def test_is_common_password_uses_cache_until_cleared(tmp_path, monkeypatch):
    p = tmp_path / "common_passwords.txt"
    p.write_text("alpha\n", encoding="utf-8")

    monkeypatch.setattr("src.services.blacklist_service.BLACKLIST_FILE", p)
    blacklist_service._cached_blacklist.cache_clear()

    assert blacklist_service.is_common_password("alpha") is True
    assert blacklist_service.is_common_password("beta") is False

    # Modify underlying file; cache should still return old content.
    p.write_text("beta\n", encoding="utf-8")

    assert blacklist_service.is_common_password("alpha") is True
    assert blacklist_service.is_common_password("beta") is False

    # Clearing cache should refresh.
    blacklist_service._cached_blacklist.cache_clear()
    assert blacklist_service.is_common_password("alpha") is False
    assert blacklist_service.is_common_password("beta") is True


def test_load_blacklist_empty_file_returns_empty_set(tmp_path, monkeypatch):
    p = tmp_path / "common_passwords.txt"
    p.write_text("\n\n# only comments\n", encoding="utf-8")

    monkeypatch.setattr("src.services.blacklist_service.BLACKLIST_FILE", p)
    blacklist_service._cached_blacklist.cache_clear()

    assert blacklist_service.load_blacklist() == set()

