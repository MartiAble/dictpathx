import pytest

from dictpathx import (
    PathConflictError,
    PathSyntaxError,
    delete_value,
    get_value,
    has_value,
    parse_path,
    set_value,
)


def test_parse_path_supports_indexes_and_escaping():
    assert parse_path(r"services.api\.v2.endpoints[1].name") == [
        "services",
        "api.v2",
        "endpoints",
        1,
        "name",
    ]


def test_parse_path_rejects_invalid_syntax():
    with pytest.raises(PathSyntaxError):
        parse_path("user..name")

    with pytest.raises(PathSyntaxError):
        parse_path("items[abc]")


def test_get_and_has_value_with_nested_data():
    payload = {"user": {"roles": [{"name": "admin"}]}}

    assert get_value(payload, "user.roles[0].name") == "admin"
    assert get_value(payload, "user.roles[1].name", default="missing") == "missing"
    assert has_value(payload, "user.roles[0].name") is True
    assert has_value(payload, "user.roles[9].name") is False


def test_set_value_builds_missing_containers():
    payload = {}

    set_value(payload, "jobs[0].meta.status", "queued")

    assert payload == {"jobs": [{"meta": {"status": "queued"}}]}


def test_set_value_can_replace_list_item():
    payload = {"jobs": ["old"]}

    set_value(payload, "jobs[0]", "new")

    assert payload["jobs"][0] == "new"


def test_set_value_detects_conflicts():
    with pytest.raises(PathConflictError):
        set_value({"jobs": "oops"}, "jobs[0].meta", "queued")


def test_delete_value_removes_keys_and_indices():
    payload = {"jobs": [{"done": False}, {"done": True}], "meta": {"version": 1}}

    assert delete_value(payload, "jobs[0]") is True
    assert payload["jobs"] == [{"done": True}]

    assert delete_value(payload, "meta.version") is True
    assert payload["meta"] == {}

    assert delete_value(payload, "meta.missing") is False
