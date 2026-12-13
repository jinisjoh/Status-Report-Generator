"""Tests for the Confluence publisher. They use a fake server: no account needed."""

import pytest

import publish_to_confluence as pc


class FakeConfluence:
    """Records each call and answers like the Confluence API would."""

    def __init__(self, existing_page=None):
        self.existing_page = existing_page
        self.calls = []

    def __call__(self, method, path, params=None, body=None):
        self.calls.append((method, path, body))
        if path.endswith("/spaces"):
            return {"results": [{"id": "55"}]}
        if method == "GET" and path.endswith("/pages"):
            return {"results": [{"id": self.existing_page}] if self.existing_page else []}
        if method == "GET":
            return {"version": {"number": 3}}
        return {"id": "900"}


def test_new_title_creates_a_page_under_the_parent():
    server = FakeConfluence()
    assert pc.publish(server, "AIPM", "Report", "<p>x</p>", parent_id="7") == ("created", "900")
    method, _, body = server.calls[-1]
    assert method == "POST"
    assert body["spaceId"] == "55" and body["parentId"] == "7"


def test_same_title_updates_the_page_with_the_next_version():
    server = FakeConfluence(existing_page="123")
    assert pc.publish(server, "AIPM", "Report", "<p>x</p>") == ("updated", "123")
    method, path, body = server.calls[-1]
    assert (method, path) == ("PUT", "/wiki/api/v2/pages/123")
    assert body["version"]["number"] == 4


def test_markdown_becomes_headings_tables_and_lists():
    result = pc.markdown_to_storage(
        "## Risks\n\n| ID | Note |\n| --- | --- |\n| R-1 | a \\| b |\n\n- **T-1** fix\n\n_None._")
    assert "<h2>Risks</h2>" in result
    assert "<td><p>a | b</p></td>" in result
    assert "<li><p><strong>T-1</strong> fix</p></li>" in result
    assert "<em>None.</em>" in result


def test_text_from_the_data_cannot_inject_markup():
    result = pc.markdown_to_storage("- <script>alert(1)</script> & more")
    assert "<script>" not in result
    assert "&lt;script&gt;" in result and "&amp; more" in result


@pytest.mark.parametrize("url", [
    "http://me.atlassian.net", "https://example.com", "https://atlassian.net.example.com",
])
def test_token_is_only_sent_to_atlassian_over_https(url):
    with pytest.raises(SystemExit):
        pc.check_base_url(url)


def test_wiki_suffix_is_accepted():
    assert pc.check_base_url("https://me.atlassian.net/wiki/") == "https://me.atlassian.net"


def test_preview_sends_nothing(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(pc, "make_requester", lambda *a: pytest.fail("network used"))
    report = tmp_path / "r.md"
    report.write_text("# My Report\n\nHello")
    pc.main([str(report)])
    output = capsys.readouterr().out
    assert "PREVIEW ONLY" in output and "Title: My Report" in output
