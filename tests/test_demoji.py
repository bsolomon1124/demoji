import datetime

import pytest

import demoji

person_tipping_hand = "💁"  # length 1
man_tipping_hand = "💁‍♂️"  # length 4
woman_tipping_hand = "💁‍♀️"  # length 4


@pytest.fixture
def tweet():
    return """\
#startspreadingthenews yankees win great start by 🎅🏾 going 5strong innings with 5k’s🔥 🐂
solo homerun 🌋🌋 with 2 solo homeruns and👹 3run homerun… 🤡 🚣🏼 👨🏽‍⚖️ with rbi’s … 🔥🔥
🇲🇽 and 🇳🇮 to close the game🔥🔥!!!….
WHAT A GAME!!..
"""


def test_setup():
    assert len(person_tipping_hand) == 1
    assert len(man_tipping_hand) == 4
    assert len(woman_tipping_hand) == 4


def test_last_downloaded_timestamp_rettype():
    ts = demoji.last_downloaded_timestamp()
    assert isinstance(ts, datetime.datetime)


def test_set_emoji_pattern_is_noop():
    # Retained for backwards compatibility; must remain safely callable.
    assert demoji.set_emoji_pattern() is None


def test_demoji_main(tweet):
    assert not demoji.findall("Hi")
    assert demoji.replace("Hi") == "Hi"
    assert not demoji.findall("2 ! $&%((@)# $)@ ")
    assert demoji.findall("The 🌓 shall rise again") == {"🌓": "first quarter moon"}
    allhands = "Someone actually gets paid to make a %s, a %s, and a %s" % (
        person_tipping_hand,
        man_tipping_hand,
        woman_tipping_hand,
    )
    assert demoji.findall(allhands) == {
        person_tipping_hand: "person tipping hand",
        man_tipping_hand: "man tipping hand",
        woman_tipping_hand: "woman tipping hand",
    }
    assert (
        demoji.replace(allhands) == "Someone actually gets paid to make a , a , and a "
    )
    assert (
        demoji.replace(allhands, "X")
        == "Someone actually gets paid to make a X, a X, and a X"
    )
    assert isinstance(demoji.last_downloaded_timestamp(), datetime.datetime)

    # Something for everyone...
    batch = [
        "😀",
        "😂",
        "🤩",
        "🤐",
        "🤢",
        "🙁",
        "😫",
        "🙀",
        "💓",
        "🧡",
        "🖤",
        "👁️‍🗨️",
        "✋",
        "🤙",
        "👊",
        "🙏",
        "👂",
        "👱‍♂️",
        "🧓",
        "🙍‍♀️",
        "🙋",
        "🙇",
        "👩‍⚕️",
        "👩‍🔧",
        "👨‍🚒",
        "👼",
        "🦸",
        "🧝‍♀️",
        "👯‍♀️",
        "🤽",
        "🤼‍♀️",
        "🏴󠁧󠁢󠁳󠁣󠁴󠁿",
        "👩‍👧‍👦",
        "🐷",
        "2️⃣",
        "8️⃣",
        "🆖",
        "🈳",
        "الجزيرة‎",
        "傳騰訊入股Reddit 言論自由不保?",
        "🇩🇯",
        "⬛",
        "🔵",
        "🇨🇫",
        "‼",
    ]
    assert len(demoji.findall(" xxx ".join(batch))) == len(batch) - 2
    assert demoji.findall(tweet) == {
        "🔥": "fire",
        "🌋": "volcano",
        "👨🏽\u200d⚖️": "man judge: medium skin tone",
        "🎅🏾": "Santa Claus: medium-dark skin tone",
        "🇲🇽": "flag: Mexico",
        "👹": "ogre",
        "🤡": "clown face",
        "🇳🇮": "flag: Nicaragua",
        "🚣🏼": "person rowing boat: medium-light skin tone",
        "🐂": "ox",
    }


def test_findall_list(tweet):
    assert len(demoji.findall_list(tweet, True)) == len(
        demoji.findall_list(tweet, False)
    )
    assert demoji.findall_list(tweet, True)
    assert demoji.findall_list(tweet, False)
    assert "santa claus" in demoji.findall_list(tweet, True)[0].lower()
    assert "🔥" == demoji.findall_list(tweet, False)[1]


def test_issue_25_strips_orphan_variation_selector():
    # https://github.com/bsolomon1124/demoji/issues/25
    s = "🔁\ufe0f sample text"
    assert demoji.replace(s) == " sample text"


def test_issue_33_heart_hands_skin_tone():
    # https://github.com/bsolomon1124/demoji/issues/33
    assert demoji.findall("🫶🏻") == {"🫶🏻": "heart hands: light skin tone"}
    assert demoji.replace("🫶🏻") == ""


def test_issue_32_kiss_person_sequences():
    # https://github.com/bsolomon1124/demoji/issues/32
    s = "🧑🏻‍❤️‍💋‍🧑🏼 🧑🏻‍❤️‍💋‍🧑🏽 🧑🏻‍❤️‍💋‍🧑🏾 🧑🏻‍❤️‍💋‍🧑🏿 🧑🏼‍❤️‍💋‍🧑🏻 🧑🏼‍❤️‍💋‍🧑🏽"
    assert demoji.replace(s).strip() == ""


@pytest.mark.parametrize("repl", [r"\g<0>", r"\1", "\\", r"C:\new\temp"])
def test_replace_treats_repl_as_literal_text(repl):
    # ``repl`` is plain text, not a regex replacement template: backslash
    # sequences in it must survive verbatim instead of re-inserting the
    # matched emoji (r"\g<0>") or raising ``re.error`` (r"\1", "\\").
    assert demoji.replace("hi 🔥!", repl) == f"hi {repl}!"


def test_replace_with_desc(tweet):
    assert (
        demoji.replace_with_desc(tweet, ":")
        == "#startspreadingthenews yankees win great start by :Santa Claus: medium-dark skin tone: going 5strong innings with 5k’s:fire: :ox:\nsolo homerun :volcano::volcano: with 2 solo homeruns and:ogre: 3run homerun… :clown face: :person rowing boat: medium-light skin tone: :man judge: medium skin tone: with rbi’s … :fire::fire:\n:flag: Mexico: and :flag: Nicaragua: to close the game:fire::fire:!!!….\nWHAT A GAME!!..\n"
    )
    assert (
        demoji.replace_with_desc(tweet, "|")
        == "#startspreadingthenews yankees win great start by |Santa Claus: medium-dark skin tone| going 5strong innings with 5k’s|fire| |ox|\nsolo homerun |volcano||volcano| with 2 solo homeruns and|ogre| 3run homerun… |clown face| |person rowing boat: medium-light skin tone| |man judge: medium skin tone| with rbi’s … |fire||fire|\n|flag: Mexico| and |flag: Nicaragua| to close the game|fire||fire|!!!….\nWHAT A GAME!!..\n"
    )


def test_replace_with_desc_emoji_that_prefixes_a_longer_sequence():
    # A bare emoji is a prefix of its skin-tone variants. The result must not
    # depend on the order in which the found emojis are replaced, so use
    # several bases and tones to make a wrong order all but certain.
    tones = ("", "🏻", "🏼", "🏽", "🏾", "🏿")
    emojis = [base + tone for base in ("👍", "👋", "👏") for tone in tones]
    expected = " ".join(f":{demoji.findall(e)[e]}:" for e in emojis)
    assert demoji.replace_with_desc(" ".join(emojis)) == expected
    assert expected.count("skin tone") == 15


@pytest.mark.parametrize(
    ("emoji", "desc"),
    [
        ("\U0001faea", "distorted face"),  # E17.0
        ("\U0001f46f\U0001f3fd", "people with bunny ears: medium skin tone"),  # E17.0
        ("\U0001faeb", "cracking face"),  # E18.0
        ("\U0001faf9\U0001f3fb", "leftwards thumb sign: light skin tone"),  # E18.0
    ],
)
def test_emoji_added_since_16_is_replaced_whole(emoji, desc):
    assert demoji.findall(emoji) == {emoji: desc}
    assert demoji.replace(f"a{emoji}b") == "ab"
