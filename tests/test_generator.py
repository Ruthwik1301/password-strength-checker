from __future__ import annotations

import pytest

from src.core.generator import generate_password


def test_generate_password_length():
    pw = generate_password(12, lowercase=True, uppercase=True, digits=True, symbols=False)
    assert len(pw) == 12


@pytest.mark.parametrize("length", [0, -1])
def test_generate_password_invalid_length(length: int):
    with pytest.raises(ValueError):
        generate_password(length)


def test_generate_password_at_least_one_class():
    with pytest.raises(ValueError):
        generate_password(10, lowercase=False, uppercase=False, digits=False, symbols=False)

