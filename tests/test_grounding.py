import json
import pytest

from rag.grounding import verify, NO_EVIDENCE, UNVERIFIED


sources = [
    {"text": "Global variables are defined outside functions."}
]


def test_valid_source():

    raw = json.dumps({
        "answer": "Outside functions [S1]",
        "citations": [
            {"id": 1, "quote": "outside functions"}
        ]
    })

    answer, refs = verify(raw, sources)

    assert answer == "Outside functions [S1]"
    assert refs[0]["source_id"] == 1


@pytest.mark.parametrize("raw", [
    "invalid json",
    '{"answer":"Hello","citations":[]}',
    '{"answer":"[S1]","citations":[{"id":1,"quote":"inside functions"}]}',
    '{"answer":"[S9]","citations":[{"id":9,"quote":"outside functions"}]}',
])
def test_invalid_source(raw):

    assert verify(raw, sources) == (UNVERIFIED, [])


def test_no_evidence():

    raw = '{"answer":"","citations":[]}'

    assert verify(raw, sources) == (NO_EVIDENCE, [])
