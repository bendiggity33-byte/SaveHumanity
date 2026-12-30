"""Central configuration. All thresholds live here so gates are auditable and
pre-registrations can pin them before the first bet."""
from __future__ import annotations

import os
from dataclasses import dataclass, field

# --- Kalshi (DEMO ONLY — real-money trading is hard-disabled) ---
# Host split (Kalshi docs, 2026-12-24; demo GET cutoff 2026-12-28):
#   * every GET (public markets AND authenticated account reads: balance,
#     orders, fills, positions) must go to the dedicated READ host;
#   * POST/PUT/DELETE (order submission/cancel) stay on the TRADING host
#     (the read host refuses writes with 403);
#   * the shared host accepts both reads and writes.
# Evidence: pipeline_summary.json / auth_check_summary.json at base commit
# 0138910 show HTTP 410 `read_endpoint_moved` on GET /exchange/status and
# GET /markets against the old single-host client, which killed the whole
# collect cycle. Past sessions never migrated because the split post-dates
# them. Docs: https://docs.kalshi.com/getting_started/api_environments
# Signing is unaffected: Kalshi signs timestamp+method+full path, never the
# hostname. WebSocket addresses are unchanged by the split.
KALSHI_DEMO_READ_BASE_URLS = [
    "https://external-api-read.demo.kalshi.co/trade-api/v2",
]
KALSHI_DEMO_TRADE_BASE_URLS = [
    "https://external-api.demo.kalshi.co/trade-api/v2",
]
KALSHI_DEMO_SHARED_BASE_URLS = [
    "https://demo-api.kalshi.co/trade-api/v2",
]
# Union, read-host first: existing GET-only callers that take
# KALSHI_DEMO_BASE_URLS[0] now land on the correct host by construction.
KALSHI_DEMO_BASE_URLS = (
    KALSHI_DEMO_READ_BASE_URLS + KALSHI_DEMO_TRADE_BASE_URLS
    + KALSHI_DEMO_SHARED_BASE_URLS
)
KALSHI_DEMO_WS_URLS = [
    "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2",
    "wss://demo-api.kalshi.co/trade-api/ws/v2",
]
ALLOW_REAL_MONEY = False  # hard guard: never place real-money orders


@dataclass
class Config:
    # staking: STANDARDIZED 1-unit confidence system (v2 pre-registrations,
    # session arena/3210d634). 1 unit = 1 unit_fraction of bankroll, and NO
    # trade ever exceeds 1.0 units. Confidence tiers (mirrors
    # config/ha7ce56db0e4__staking.json):
    #   High   1.00 units  disagreement <= tier_high_max_disagreement AND EV >= tier_high_min_ev
    #   Medium 0.50 units  disagreement <= tier_med_max_disagreement  AND EV >= tier_med_min_ev
    #   Low    0.25 units  EV > 0 but below Medium thresholds
    #   None   0 units     EV <= 0
    # Fractional Kelly is logged as a cross-check only; it never sizes a bet.
    bankroll_usd: float = 1000.0  # demo bankroll baseline; overwritten from API when live
    unit_fraction: float = 0.01  # 1 unit = 1% of bankroll
    max_units_per_trade: float = 1.0  # standardized cap: one unit maximum per event
    # Hard contract-count cap (#109: a 3,000-contract TRADE at $0.005 was
    # logged by a legacy branch-local system). Dollar risk per unit is
    # already capped by floor(units*unit_usd/price), but at penny prices
    # that formula alone yields absurd contract counts; this cap binds
    # below ~2c at the default $10 unit and never affects normal prices.
    max_contracts_per_trade: int = 500
    tier_high_units: float = 1.0
    tier_medium_units: float = 0.5
    tier_low_units: float = 0.25
    tier_high_max_disagreement: float = 0.03
    tier_high_min_ev_usd: float = 0.05
    tier_med_max_disagreement: float = 0.08
    tier_med_min_ev_usd: float = 0.02
    max_daily_units: float = 20.0
    # exit discipline (pre-registered in v2 specs; see exits.py). Evaluated
    # every cycle for every open position; first matching rule wins.
    exit_hard_stop_fraction: float = 0.50   # held-side price <= 50% of entry -> EXIT
    # v3 amendment (session sh20e0bddf, evidence: trade 1 exited $0.02->$0.01
    # for -$1.25 while EV_now was still +$0.250): the percentage hard stop
    # additionally requires an absolute adverse move of at least this many
    # dollars, so one-cent penny noise can never force an exit by itself.
    # Applies only to sub-$0.10 entries in practice (50% of >=$0.10 is >=$0.05).
    exit_hard_stop_min_adverse_usd: float = 0.05
    exit_stop_loss_usd: float = 0.10        # adverse move >= $0.10 (same threshold as jump alerts) -> EXIT
    exit_take_profit_usd: float = 0.30      # favorable move >= $0.30 -> EXIT (lock in; re-entry must re-pass gates)
    exit_take_profit_price: float = 0.90    # held-side price >= $0.90 -> EXIT regardless of entry
    min_ev_per_contract_usd: float = 0.03
    # SH-STRAT-005 (market-derived slate): the model must disagree with the
    # executable ASK by at least this probability before a signal is
    # considered, so a 1-cent quote noise cannot be read as an edge.
    min_edge_prob: float = 0.03
    fee_rate: float = 0.07  # assumption on price*(1-price); VERIFY vs current Kalshi fee schedule
    # validation gates (a bet needs >=min_gate_fraction AND all hard gates)
    min_gate_fraction: float = 0.75
    hard_gates: tuple = ("PROVENANCE", "RISK_LIMITS")
    max_estimator_disagreement: float = 0.15
    max_luck_z: float = 2.0
    min_simulations: int = 10_000
    max_mc_stderr: float = 0.005
    max_injury_swing: float = 0.10
    max_market_spread_usd: float = 0.06
    min_market_open_interest: int = 50
    max_event_exposure_fraction: float = 0.20
    # Decided-event refusal (session 0a49a1c5, 2026-12-26). A demo event whose
    # book already prices one club at >= this YES bid (equivalently the other
    # club's YES ask <= 1 - this) has been decided on the exchange even when
    # its close_time is still in the future. Live cycle 2026-12-26T00:45Z
    # bought 125 LAL YES at $0.02 while PHI was quoted bid 0.99/ask 1.00.
    slate_decided_price_usd: float = 0.95
    # A demo event whose date (from the event ticker) is before today is
    # refused: a stale slate row must never be ordered. Off only for replays.
    slate_allow_past_event_dates: bool = False
    # Slate-only hard gates: AGREEMENT is hard here (the live incident passed
    # 9/10 gates with a 0.52 estimator disagreement). The global
    # ``hard_gates`` tuple, used by the sports profile, is unchanged.
    slate_hard_gates: tuple = ("PROVENANCE", "RISK_LIMITS", "AGREEMENT")
    # Edge sanity (a0e84508): audit of the demo ledger found a 2-cent NBA
    # contract entered with model 26% vs ask 2% (gap 0.24, EV 0.24/contract)
    # that passed 9/10 gates because EDGE/EV were soft. A gap this large means
    # the model, not the market, is wrong; sub-10-cent asks carry tick-size
    # noise (one tick is a 50% move, which trips the 50% hard stop instantly).
    min_entry_price_usd: float = 0.10
    max_model_market_gap: float = 0.20
    # Market-slate (SH-STRAT-005) path: these gates are HARD, i.e. a bet
    # without a positive, sane, non-noise edge can never be executed even if
    # 8 of 10 gates pass. The main pipeline keeps hard_gates unchanged.
    market_hard_gates: tuple = ("PROVENANCE", "RISK_LIMITS", "EDGE_VS_MARKET", "EDGE_EV")
    # Exchange-resolution settlement (session sh_4b843912): settle open
    # demo trades from Kalshi's OWN settled-market `result` (stored in
    # market_resolutions by kalshi_markets.ingest_resolutions) instead of
    # waiting for a verified official final that market-slate events never
    # produce. Default OFF: frozen strategy specs promise official-final
    # settlement, and enabling this for emitting strategies is an owner
    # policy decision (Issues #97 family). The dry-run planner
    # (resolution_settlement.settle_from_resolutions) always reports what
    # WOULD settle; live writes require this flag.
    settle_from_kalshi_resolutions: bool = False
    # simulation
    n_simulations: int = 20_000
    rng_seed: int = 20261225
    pace_sd: float = 0.05  # shared game-pace factor sd (drives prop correlation / rho)
    # freshness SLAs (hours)
    sla_schedule_h: float = 24.0
    sla_injuries_h: float = 12.0
    sla_stats_h: float = 168.0
    sla_market_h: float = 1.0
    # price-move alerting
    move_alert_usd: float = 0.10
    logloss_epsilon: float = 1e-12
    series_categories: dict = field(default_factory=lambda: {
        "KXNRA": "NBA", "KXNBAGAME": "NBA", "KXNBA": "NBA",
        "KXNFL": "NFL", "KXNCAAF": "NCAA Football",
        "KXNCAAM": "NCAA Men's Basketball", "KXNCAAWB": "NCAA Women's Basketball",
        "KXBTC": "Crypto", "KXETH": "Crypto",
        "KXHIGH": "Weather", "KXLOW": "Weather", "KXPRECIP": "Weather", "KXWIND": "Weather",
        # KXLOWE (Lowe's KPI series) must win over the KXLOW weather prefix:
        # categorize_series matches longest-prefix-first, and no demo weather
        # series starts with KXLOWE (DB-verified 2026-12-29: KXLOWC*/KXLOWT*
        # only) — audit #81, was miscategorizing Lowe's tickers as Weather.
        "KXLOWE": "Companies",
        "KXMENTION": "Mentions", "KXPRES": "Elections/Politics", "KXPRIM": "Elections/Politics",
        "KXGOLD": "Commodities", "KXOIL": "Commodities",
        "KXFED": "Economics", "KXCPI": "Economics",
        "KXCOMPANY": "Companies", "KXSPX": "Finance", "KXINX": "Finance",
        # --- Evidence-based extension (session arena/3907b619, 2026-12-26) ---
        # Every prefix below was verified against titles of rows already in
        # data/savehumanity.db (kalshi_demo ingest). Before this change 10,686
        # of 26,219 demo markets (41%, 358 series prefixes) fell into "Other";
        # see reports/SESSION_2026-12-26__sh3907b619__DEEP_ANALYSIS.md for the
        # per-prefix evidence table. categorize_series matches longest prefix
        # first, and market upserts refresh `category` on re-ingest, so stored
        # rows self-heal on the next live cycle with no DB rewrite here.
        # Crypto beyond BTC/ETH (titles: "Ripple price...", "SOL price...",
        # "BNB price...", "Dogecoin price...", "Shiba Inu price range..."):
        "KXXRP": "Crypto", "KXSOL": "Crypto", "KXBNB": "Crypto",
        "KXHYPE": "Crypto", "KXDOGE": "Crypto", "KXSHIBA": "Crypto",
        "KXCRYPTOLEAD15M": "Crypto",
        # Perps/futures-style: "Demo BTC at or above ... USD" hourly contracts.
        "KXDEMOFUT": "Perps/Futures",
        # Politics (titles: presidential actions / executive orders / approval):
        "KXTRUMPACT": "Politics", "KXTRUMPNOMNUM": "Politics",
        "KXEOWEEK": "Politics", "KXAPRPOTUS": "Politics",
        # Weather beyond the temperature series ("Will it rain in ...",
        # ERCOT grid peak load - weather-driven demand; VERIFY grouping):
        "KXRAIN": "Weather", "KXTXERCOT": "Weather",
        # Commodities/energy ("WTI crude oil settlement...", "Diesel Price...",
        # "average gas prices..."):
        "KXWTIW": "Commodities", "KXDIESEL": "Commodities", "KXAAAGAS": "Commodities",
        # Economics/activity ("TSA passenger screenings...", "...transit calls
        # through the Strait of Hormuz / Panama Canal / Suez Canal..."):
        "KXTSAD": "Economics", "KXHORMUZ": "Economics",
        "KXBABELMANDEB": "Economics", "KXPANAMA": "Economics", "KXSUEZ": "Economics",
        # Culture ("Will Justin Bieber have above 24.5M daily views..."):
        "KXYTVIEWS": "Culture",
        # Multivariate combos (kept distinct so reports can exclude them;
        # ingest normally filters them via mve_filter=exclude):
        "KXMVE": "Multivariate (MVE)",
        # Other tracked sports leagues present in the demo ingest:
        "KXNHL": "NHL",
        "KXEPL": "Soccer", "KXENGNL": "Soccer", "KXEFL": "Soccer",
        "KXBELGIANPL": "Soccer", "KXTHAIL1": "Soccer", "KXIDNSL": "Soccer",
        "KXSCOCHAMP": "Soccer", "KXSCOTTISHPREM": "Soccer",
        "KXBUNDESLIGA": "Soccer", "KXLIGAMX": "Soccer",
        "KXLIGAPORTUGAL": "Soccer", "KXBOTOLA": "Soccer",
        "KXALEAGUEW": "Soccer", "KXAFCCL": "Soccer",
        "KXESOCCERGAME": "Esports", "KXEFOOTBALLGAME": "Esports",
        "KXEBASKETBALLGAME": "Esports", "KXDOTA2": "Esports", "KXCS2": "Esports",
        "KXJBLEAGUE": "Intl Basketball", "KXBSL": "Intl Basketball",
        "KXCBA": "Intl Basketball", "KXBBL": "Intl Basketball",
        "KXKBL": "Intl Basketball", "KXNBL": "Intl Basketball",
        "KXVTB": "Intl Basketball", "KXLKL": "Intl Basketball",
        "KXABA": "Intl Basketball", "KXISL": "Intl Basketball",
        "KXLNBELITE": "Intl Basketball", "KXEUROCUP": "Intl Basketball",
        "KXNBBGAME": "Intl Basketball",
        "KXITF": "Tennis", "KXT20MATCH": "Cricket", "KXODIMATCH": "Cricket",
        "KXLMP": "Baseball", "KXKHL": "Intl Hockey", "KXLIGMAG": "Intl Hockey",
        # Second wave (same session, same title-evidence standard):
        "KXUAEPL": "Soccer", "KXISRPL": "Soccer", "KXSAUDIPL": "Soccer",
        "KXLALIGA": "Soccer", "KXSERIEA": "Soccer", "KXSERIEB": "Soccer",
        "KXALEAGUE": "Soccer", "KXARGLNB": "Soccer",
        "KXEUROLEAGUE": "Intl Basketball", "KXPLK": "Intl Basketball",
        "KXBNBL": "Intl Basketball", "KXLBPRC": "Intl Basketball",
        "KXSHL": "Intl Hockey", "KXAHL": "Intl Hockey", "KXELH": "Intl Hockey",
        "KXWT20": "Cricket", "KXLIDOM": "Baseball",
        "KXGOODHOPE": "Economics", "KXTAIWANSTRAIT": "Economics",
        "KXBOSPORUS": "Economics", "KXMALACCA": "Economics",
        "KXTRUMPAPPROVE": "Politics", "KXVHAPRPOTUS": "Politics",
        "KXACTBLUE": "Politics",
        "KXTRUTHSOCIAL": "Mentions", "KXTRUMPPHOTO": "Mentions",
        # Tech/Science ("Open-weight share of token volume above ..."):
        "KXOPENSOURCESHARE": "Tech/Science",
        # Third wave (session sh_6cc22927, 2026-12-28; every title of these
        # series in the demo DB verified: V.League 1 titles are goals/BTTS
        # soccer markets; artist-streams titles are Luminate music streams):
        "KXVLEAGUE1": "Soccer", "KXARTISTSTREAMSY": "Culture",
        # Fourth wave (session sh_4b843912, 2026-12-28; every title of these
        # series in the demo DB verified):
        # FX hourly pairs ("Will USD/ZAR be above 17.8300 at 9:00 PM ET...",
        # 13 series x 40 rows = 520 markets in Other before this mapping):
        "KXUSD": "Economics",
        # KXQUICKSETTLE deliberately NOT mapped (session sh_4b843912
        # considered "Culture" for its "1+1 = 2/3" novelty titles, then
        # reverted): a prior session froze it as the canonical "mystery/
        # joke series stays Other" case (test_snowm_series_categorize_as_
        # weather). Respecting frozen categorization beats relitigating.
        # Hourly temperature reads ("Will the temp in Miami be above
        # 71.99° on Dec 27...", 80 rows) and music-chart series ("Will Tus
        # Mentiras be #1 on the Billboard Mexico Songs chart...", 50 rows)
        # plus the Truflation commodity index ("Will the Truflation EV
        # Commodity Index ... be above 9...", 15 rows) — all titles verified
        # in the demo DB 2026-12-28 (session sh_4b843912). Eight tiny
        # *_GAME series (4-15 rows each, team-name-only evidence) stay
        # "Other" by design.
        "KXTEMP": "Weather",
        "KX1SONGMEXICO": "Culture", "KX2SONGMEXICO": "Culture",
        "KXTRUEV": "Commodities",
        # Merge-resolution wave (session sh_4b843912, 2026-12-28): hourly
        # Nasdaq-100 level contracts ingested by post-branch refresh cycles
        # on main ("Will the Nasdaq-100 be above 29989.99 at the end of
        # Dec 29, 2026...", 2,612 rows in the merged DB — all titles verified):
        "KXNASDAQ": "Finance",
        # Fifth wave (session arena/2f20767d, 2026-12-29; every title below
        # verified in the stored demo DB audit): Truth Social endorsement
        # counts ("Will Trump endorse at least 3 people on Truth Social
        # this week?"), Mamdani executive-order counts, VoteHub approval
        # thresholds, daily copper close prices, Northstar snow totals
        # ("Above 255 inches"), Israeli league game winners/ties.
        "KXTRUMPENDORSEMENTS": "Politics", "KXMAMDANIEO": "Politics",
        "KXTRUMPVH": "Politics", "KXCOPPERD": "Commodities",
        "KXNORTHSTARSNOW": "Weather", "KXISRNLGAME": "Soccer",
        # Sixth wave (session arena/cf6683c7, 2026-12-30; merged with the
        # same-content sixth waves arena/145520e3 + sh59258a41 that reached
        # main — overlapping Golf/Boxing/Rugby/Tennis/Cricket/Serie C
        # mappings are identical on both sides). Every prefix below was
        # verified against the titles of the stored demo rows in
        # data/savehumanity.db (mode=ro). These were all in "Other" before
        # this change (market-side coverage of the 8 expansion sports plus
        # adjacent evidenced series). KXSERIEA/KXSERIEB/KXITF prefixes
        # already existed; KXITFW kept explicit from main (KXITF already
        # covered it; the narrower prefix just makes the tennis mapping
        # obvious).
        # Soccer (Reg Time / BTTS / advance markers, and league-named clubs:
        # KXSERIECGAME=Italian Serie C "Tie is the result"/Ospitaletto/
        # Lumezzane/Crotone; KXCOPPAITALIAGAME=Italian Coppa Italia Reg
        # Time; KXCOPADOBRASILGAME=Copa do Brasil Reg Time; KXTACAPORTGAME=
        # Taca de Portugal Reg Time; KXINDSLGAME=Indian Super League
        # Odisha/East Bengal/Kerala with ties; KXHKPLGAME=Hong Kong Premier
        # League ties; KXMYSL*=Malaysia Super League Penang FA/Kuching
        # City/Brunei DPMM, goals totals/BTTS semantics):
        "KXSERIEC": "Soccer", "KXCOPPAITALIA": "Soccer",
        "KXCOPADOBRASIL": "Soccer", "KXTACAPORT": "Soccer",
        "KXINDSL": "Soccer", "KXHKPL": "Soccer", "KXMYSL": "Soccer",
        # Golf (KXPGATOUR: "Masters Tournament: Brooks Koepka wins"):
        "KXPGATOUR": "Golf",
        # Boxing (KXBOXING: "Jean Carlos Vargas wins", "Kazuto Ioka wins"):
        "KXBOXING": "Boxing",
        # Rugby (KXPREMMATCH: English Premiership rugby union — Northampton
        # Saints / Harlequin FC / Gloucester / Bristol Bears; all rugby):
        "KXPREMMATCH": "Rugby",
        # Tennis (KXSIXKINGSMATCH: Six Kings Slam, Zverev/Djokovic — tennis):
        "KXSIXKINGSMATCH": "Tennis",
        # Cricket (KXWODIMATCH: "Uttarakhand Women wins"/"Chhattisgarh
        # Women wins" — Indian women's domestic one-day cricket):
        "KXWODIMATCH": "Cricket",
        # International basketball (league-named clubs, all point-spread/
        # points-total semantics, no ties): KXNBB*=Novo Basquete Brasil
        # (EC Uniao Corinthians; "by over N points" + 150+/165+ point
        # totals), KXBBSERIEAGAME=Italy Lega Basket Serie A (Pallacanestro
        # Varese/Olimpia Milano), KXACBGAME=Spain ACB (Valencia Basket/
        # Obradoiro/Bilbao), KXTBLGAME=Turkiye basketball (OGM
        # Ormanspor/MKE Ankaragucu), KXCNBLGAME=China NBL, KXLPBCGAME=
        # Colombia LPB (Toros de Sincelejo/Leones de Barranquilla),
        # KXWNBLGAME=Australia WNBL, KXWKBLGAME=Korea WKBL, KXWCBAGAME=
        # China WCBA (women), KXEASLGAME=East Asia Super League, KXNKLGAME=
        # Lithuania NKL, KXKLSGAME=Serbia KLS (KK Tamis/KK Vojvodina),
        # KXSESBLGAME=Sweden (KFUM Umea/BC Lulea), KXBIHD1GAME=Bosnia H1,
        # KXCZENBLGAME=Czech NBL (USK Prague/Slavia Prague), KXINLGAME=
        # Israel NBL (Ironi Nahariya/Elitzur Yavne BC), KXNBIGAME=Hungary
        # NB I (Kaposvari KK/Falco Szombathely), KXSLB*=Super League
        # Basketball UK (Surrey 89ers/Newcastle Eagles), KXLATESTGAME=
        # Baltics (BC Parnu/BC Kalev/Keila), KXSKLGAME=Slovenia
        # (Zlatorog Lasko/KD Ilirija):
        "KXNBB": "Intl Basketball", "KXBBSERIEA": "Intl Basketball",
        "KXACB": "Intl Basketball", "KXTBL": "Intl Basketball",
        "KXCNBL": "Intl Basketball", "KXLPBC": "Intl Basketball",
        "KXWNBL": "Intl Basketball", "KXWKBL": "Intl Basketball",
        "KXWCB": "Intl Basketball", "KXEASL": "Intl Basketball",
        "KXNKL": "Intl Basketball", "KXKLS": "Intl Basketball",
        "KXSESBL": "Intl Basketball", "KXBIHD1": "Intl Basketball",
        "KXCZENBL": "Intl Basketball", "KXINL": "Intl Basketball",
        "KXNBIG": "Intl Basketball", "KXSLB": "Intl Basketball",
        "KXLATESTGAME": "Intl Basketball", "KXSKLGAME": "Intl Basketball",
        # International hockey (KXLIIGAGAME: Finnish SM-liiga — KooKoo
        # Kouvola/Jokerit Helsinki/TPS Turku/HPK):
        "KXLIIGA": "Intl Hockey",
        # Baseball (KXABLGAME: Sydney Blue Sox/Brisbane Bandits — Australian
        # Baseball League; NOT basketball):
        "KXABL": "Baseball",
        # Lacrosse (KXNLLGAME: National Lacrosse League — Georgia Swarm/
        # Colorado Mammoth/Vancouver Warriors/Rochester Knighthawks):
        "KXNLL": "Lacrosse",
        # Darts (KXDARTSMATCH: named darts fixtures):
        "KXDARTS": "Darts",
        # Chess (KXTITLEDTUESDAY/KXTITLEDTUESTOP: chess.com 'Titled
        # Tuesday' — named grandmaster field winners/Top 3 finishers):
        "KXTITLEDTUESDAY": "Chess", "KXTITLEDTUESTOP": "Chess",
        # Explicit WTA-forward alias kept from main's sixth wave (KXITFW
        # prefix: women's ITF matches; covered by KXITF already, spelled out
        # there for clarity):
        "KXITFW": "Tennis",
    })

    @classmethod
    def from_env(cls) -> "Config":
        c = cls()
        env = os.environ
        def f(name, cur):
            return float(env[name]) if name in env else cur
        c.bankroll_usd = f("SH_BANKROLL_USD", c.bankroll_usd)
        c.n_simulations = int(env.get("SH_N_SIMULATIONS", c.n_simulations))
        c.rng_seed = int(env.get("SH_RNG_SEED", c.rng_seed))
        return c

    @property
    def unit_usd(self) -> float:
        return round(self.bankroll_usd * self.unit_fraction, 2)


# Token heuristics for tickers whose series prefix is not in
# series_categories (session sh76c8e7e5). Tokens are the '-'-separated
# segments of series/event tickers, so e.g. KXPERP-BTC... or an event
# ticker containing BTC classify without inventing series names.
_TOKEN_CATEGORIES = (
    ({"PERP", "PERPS"}, "Perps (crypto/finance)"),
    ({"BTC", "BITCOIN", "ETH", "ETHEREUM", "DOGE", "DOGECOIN", "SOL", "SOLANA",
      "XRP", "CRYPTO"}, "Crypto"),
    ({"MENTION", "MENTIONS"}, "Mentions"),
    ({"PRECIP", "RAIN", "SNOW", "WIND", "TEMP", "TEMPERATURE", "HURRICANE",
      "TORNADO"}, "Weather"),
    ({"SENATE", "CONGRESS", "GOVERNOR", "ELECTION", "ELECTIONS", "VOTE"},
     "Elections/Politics"),
    ({"CPI", "FOMC", "PAYROLL", "PAYROLLS", "INFLATION", "GDP", "UNEMPLOYMENT"},
     "Economics"),
    ({"GOLD", "SILVER", "COPPER", "OIL", "WTI", "BRENT", "NATURALGAS"},
     "Commodities"),
    ({"SPX", "QQQ", "INX", "DOW", "NASDAQ", "R2000"}, "Finance"),
    ({"EARNINGS", "IPO", "COMPANY", "STOCK", "STOCKS"}, "Companies"),
    ({"OSCARS", "GRAMMY", "GRAMMYS", "EMMY", "EMMYS", "MOVIE", "BOXOFFICE",
      "SUPERBOWL", "WORLDUP"}, "Culture"),
    # Sports expansion tokens (sessions arena/cf6683c7 + arena/145520e3 +
    # sh59258a41). Prefix mappings above cover the stored demo series; these
    # tokens catch dash-separated event tickers whose series prefix is not
    # yet mapped. Token match is exact whole-token equality, so series-glued
    # tokens like KXUFCMATCH deliberately do NOT match — and "PGATOUR" (one
    # token) does not fire either (KXPGATOUR is prefix-mapped, and GOLD
    # stays Commodities). "MASTERS" is intentionally NOT a token. MMA has no
    # stored series yet (0 rows, no UFC/MMA titles at audit 2026-12-30);
    # UFC/MMA tokens are forward-looking and categorize nothing until such a
    # ticker appears.
    ({"NHL"}, "NHL"),
    ({"SOCCER", "EPL", "MLS", "LALIGA", "BUNDESLIGA", "SERIEA", "SERIEB"}, "Soccer"),
    ({"TENNIS", "ATP", "WTA"}, "Tennis"),
    ({"GOLF", "PGA", "LPGA"}, "Golf"),
    ({"CRICKET"}, "Cricket"),
    ({"BOXING"}, "Boxing"),
    ({"UFC", "MMA", "BELLATOR", "PFL"}, "MMA"),
    ({"RUGBY", "NRL"}, "Rugby"),
    ({"LACROSSE", "NLL"}, "Lacrosse"),
    ({"DARTS"}, "Darts"),
    ({"CHESS"}, "Chess"),
)


def categorize_series(ticker_or_series: str, cfg: Config) -> str:
    s = (ticker_or_series or "").upper()
    for prefix, cat in sorted(cfg.series_categories.items(), key=lambda kv: -len(kv[0])):
        if s.startswith(prefix):
            return cat
    # Monthly-snow series glue the city code to a SNOWM suffix with no '-'
    # token (KXDCSNOWM, KXBOSSNOWM, ...). Verified 2026-12-28 against the
    # titles of all 232 demo rows carrying such series in data/savehumanity.db:
    # every title is "Snow in <city> ... Above N inches" (session sh_6cc22927).
    first_token = s.replace("_", "-").split("-")[0] if s else ""
    if first_token.endswith("SNOWM"):
        return "Weather"
    tokens = {t for t in s.replace("_", "-").split("-") if t}
    # series tickers glue the asset token to the KX prefix (KXPERP, KXBTC...):
    tokens |= {t[2:] for t in tokens if t.startswith("KX") and len(t) > 2}
    for wanted, cat in _TOKEN_CATEGORIES:
        if tokens & wanted:
            return cat
    return "Other"
