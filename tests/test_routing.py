import pytest
from agent.routing import route_question


@pytest.mark.parametrize("question, expected", [
    ("سلام", (False, False)),
    ("شیءگرایی چیه؟", (False, False)),
    ("اسلاید ۴۳ رو توضیح بده", (False, True)),
    ("PDF", (False, True)),
    ("طبق جزوه استادم الگوریتم چیه؟", (True, True)),
    ("بر اساس جزوه متغیر سراسری چیه؟", (True, True)),
])
def test_routing(question, expected):

    assert route_question(question) == expected
