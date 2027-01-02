"""Keep the live walkthrough, project links and evidence ledger in sync."""
from pathlib import Path
import re

HTML = (Path(__file__).resolve().parents[1] / "site/index.html").read_text(encoding="utf-8")


def test_pins_have_source_and_evidence():
    cards = re.findall(r'<article id="([^"]+)" class="project flagship-card reveal">(.*?)</article>', HTML, re.S)
    assert [name for name, _ in cards] == [
        "eval-gate", "auditable-llm-eval", "mcp-guard", "agent-harness", "judge-anchor", "tmaudit"
    ]
    for name, card in cards:
        assert f"<h3>{name}</h3>" in card
        assert f"https://github.com/aidless/{name}" in card
        assert f'<strong role="cell">{name}</strong>' in HTML


def test_internal_links_and_example():
    ids = re.findall(r'\bid="([^"]+)"', HTML)
    assert len(ids) == len(set(ids))
    assert set(re.findall(r'href="#([^"]+)"', HTML)) <= set(ids)
    assert "422 / 480" in HTML and "387 / 480" in HTML
    assert f"−{100 * (422 - 387) / 480:.2f} pp" in HTML
    assert "F03-005" in HTML
