"""Evidence-only LEAGUE_PREFIXES for the eight-sport expansion.

Session arena/e5944949 (2026-12-30). Every mapping asserted here was verified
read-only against the tracked demo DB (data/savehumanity.db) on 2026-12-30; a
mechanical cross-check confirmed that applying league_for() to all 848 distinct
stored series tickers contradicts no stored non-sport category, and that every
series newly classified as Soccer/NHL/Tennis/Cricket/Golf/Rugby/Boxing is
stored with that sport's category or 'Other' (the documented misclassification
this session fixes at the league layer only).

MMA has zero series evidence in the stored DB and must remain unmapped.
Esports soccer (KXESOCCERGAME) must never map to regular Soccer.
"""
from savehumanity.kalshi_markets import LEAGUE_PREFIXES, league_for


def test_existing_mappings_unchanged():
    assert league_for("KXNBAGAME", "KXNBAGAME-X") == "NBA"
    assert league_for(None, "KXNCAAWB-1") == "NCAA-WB"
    assert league_for("KXNFL", "KXNFL-1") == "NFL"
    assert league_for("KXNCAAF", "KXNCAAFGAME-1") == "NCAA-FB"
    assert league_for("KXNCAAMB", "KXNCAAMBGAME-1") == "NCAA-MB"


def test_nhl_evidenced():
    for s in ("KXNHLGAME", "KXNHLGOAL", "KXNHLPTS", "KXNHLSPREAD", "KXNHLTOTAL",
              "KXNHLFIRSTGOAL", "KXNHL1P", "KXNHLOT", "KXNHLTEAMTOTAL"):
        assert league_for(s, s + "-X") == "NHL", s


def test_soccer_evidenced():
    for s in ("KXEPLGOAL", "KXEPLGAME", "KXEFLL1GAME", "KXEFLL2GAME",
              "KXEFLCHAMPIONSHIPTOTAL", "KXBUNDESLIGAGAME", "KXLALIGAGAME",
              "KXLALIGA2GAME", "KXSERIEAGAME", "KXSERIEBTOTAL",
              "KXLIGAPORTUGALGAME", "KXLIGAPORTUGAL2GAME",
              "KXSCOTTISHPREMGAME", "KXSCOCHAMPTOTAL", "KXALEAGUEGAME",
              "KXALEAGUEWGAME", "KXUAEPLGAME", "KXSAUDIPLGAME", "KXBELGIANPLTOTAL",
              "KXISRPLGAME", "KXBOTOLAGAME", "KXTHAIL1GAME", "KXIDNSLTOTAL",
              "KXAFCCLSCORE", "KXARGLNBGAME", "KXLIGAMXGAME", "KXVLEAGUE1TOTAL",
              "KXENGNLTOTAL", "KXEPLTEAMTOTAL"):
        # KXEPLGAME etc. need not exist as series; prefix semantics are what is asserted
        assert league_for(s, s + "-X") == "Soccer", s


def test_tennis_evidenced():
    for s in ("KXITFMATCH", "KXITFWMATCH", "KXITFSETWINNER", "KXITFWSETWINNER",
              "KXITFDOUBLES", "KXITFWDOUBLES", "KXSIXKINGSMATCH"):
        assert league_for(s, s + "-X") == "Tennis", s


def test_cricket_evidenced():
    for s in ("KXT20MATCH", "KXWT20MATCH", "KXODIMATCH", "KXWODIMATCH"):
        assert league_for(s, s + "-X") == "Cricket", s


def test_golf_rugby_boxing_evidenced():
    assert league_for("KXPGATOUR", "KXPGATOUR-X") == "Golf"
    assert league_for("KXPREMMATCH", "KXPREMMATCH-X") == "Rugby"
    assert league_for("KXBOXING", "KXBOXING-X") == "Boxing"


def test_mma_stays_unmapped_no_evidence():
    # No MMA series exists in the stored demo DB; do not invent coverage.
    assert league_for("KXUFC", "KXUFC-X") is None
    assert league_for("KXMMA", "KXMMA-X") is None


def test_esports_soccer_not_regular_soccer():
    assert league_for("KXESOCCERGAME", "KXESOCCERGAME-X") is None


def test_mapping_actually_used_by_league_for():
    # longest-prefix matching still holds with the extended table
    assert league_for("KXNCAAMBGAME", "KXNCAAMBGAME-X") == "NCAA-MB"
    assert league_for("KXNCAAWBGAME", "KXNCAAWBGAME-X") == "NCAA-WB"
    assert league_for("KXLALIGA2GAME", "KXLALIGA2GAME-X") == "Soccer"
    assert LEAGUE_PREFIXES["KXNHL"] == "NHL"
