"""Post copy: numbers come from the row, and the checklist catches the usual mistakes."""
import pytest

import boba_index as bi
import post_copy as pc

VERDICT = "Worth the drive? Not really. In the area? Why not."


def drink(**over):
    row = dict(episode_no=1, shoot_date="2026-12-12", state="TX", metro="DFW", city="Plano",
               shop_name="ChaHalo", drink_role="control", drink_name="Osmanthus Oolong Milk Tea",
               size_oz=20, price_usd=8.65, sugar_level="50%", ice_level="No ice",
               pearls_30=22, tea_30=27, sweetness_20=17, value_20=13, verdict_line=VERDICT)
    row.update(over)
    return bi.validate(row)


def test_episode_one_copy_passes_and_matches_the_card():
    d = drink(); c = pc.build(d)
    assert pc.lint(c, d) == []
    assert c["title"] == "Is ChaHalo in Plano worth the drive? Boba review"
    first_two = c["description"].split("\n")[:2]
    assert first_two[1] == "Boba Index 79/100, not Certified · 43¢/oz ($8.65 w/ tax · 20 oz)"
    assert "Pearls 22/30 · Tea 27/30 · Sweetness 17/20 · Value 13/20" in c["description"]
    assert "Sugar 50% · No ice" in c["description"] and VERDICT in c["description"]
    assert c["description"].endswith("#boba #bubbletea #bobaindex #planoboba")
    assert c["caption"].endswith("#boba #bubbletea #bobatok #dfwfood #bobaindex")
    assert c["cover"] == "CERTIFIED?"
    assert c["pinned"].startswith("Where to next?")


def test_titles_never_show_the_score_and_fit():
    d = drink(pearls_30=30, tea_30=30, sweetness_20=20, value_20=20)
    for t in pc.title_candidates(d):
        assert len(t) <= pc.TITLE_MAX and "100" not in t


def test_long_shop_names_drop_titles_that_wont_fit():
    d = drink(shop_name="The Extremely Long Named Tea House", city="Rancho Cucamonga", state="CA", metro="LA")
    assert all(len(t) <= pc.TITLE_MAX for t in pc.title_candidates(d))


@pytest.mark.parametrize("change,problem", [
    (dict(title="Boba review: I tried ChaHalo and scored it 79"), "gives away the score"),
    (dict(title="A very long title about my favourite drink at ChaHalo Plano today"), "characters"),
    (dict(cover="this cover has five words"), "cover text"),
    (dict(pinned="Thanks for watching!"), "pinned comment"),
    (dict(caption="Is ChaHalo worth it?\nWhere to next?\n#boba #bubbletea"), "5 hashtags"),
])
def test_lint_catches(change, problem):
    d = drink(); c = {**pc.build(d), **change}
    assert any(problem in p for p in pc.lint(c, d)), pc.lint(c, d)


def test_lint_catches_a_changed_score():
    d = drink(); c = pc.build(d)
    c["description"] = c["description"].replace("Tea 27/30", "Tea 28/30")
    assert any("missing or changed" in p for p in pc.lint(c, d))


def test_lint_catches_a_schedule_promise():
    d = drink(); c = pc.build(d)
    c["caption"] = c["caption"].replace("Drop a shop + city.", "New video every Friday!")
    assert any("schedule" in p for p in pc.lint(c, d))


def test_no_price_means_no_price_text_and_still_passes():
    d = dict(drink()); d["price_usd"] = None
    c = pc.build(d)
    assert "¢" not in c["description"] and "w/ tax" not in c["caption"]
    assert pc.lint(c, d) == []


def test_write_names_the_file_by_episode_and_shop(tmp_path):
    d = drink()
    p = pc.write(pc.build(d), d, tmp_path, notes="Post Sunday.")
    assert p.name == "ep001-chahalo-post-copy.md"
    text = p.read_text()
    assert "Passes every check." in text and "## Notes\nPost Sunday." in text
