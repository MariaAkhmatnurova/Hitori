import pytest
from board import parse


@pytest.mark.parametrize("bad", [
    "",
    "  \n ",
    "1 2\n3",
    "1 x\n2 3",
    "a b",
    "0 1\n1 0",
    "-1 2\n2 1",
])
def test_parse_errors(bad):
    with pytest.raises(ValueError):
        parse(bad)