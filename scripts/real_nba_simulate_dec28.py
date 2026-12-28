"""Real NBA simulation for Dec 28, 2026 slate using web-researched team stats."""
import sqlite3, math, json, hashlib, sys
sys.path.insert(0, '/home/user/SaveHumanity')

DB = '/home/user/SaveHumanity/data/savehumanity.db'

def norm_ppf(p):
    if p <= 0 or p >= 1: return 0.0
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285984469534e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    if p < 0.02425:
        q = math.sqrt(-2*math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/(((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+d[4])*q+1)
    if p > 0.97575:
        q = math.sqrt(-2*math.log(1-p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/(((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+d[4])*q+1)
    q = p-0.5; r = q*q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q/(((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)

def norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))

db = sqlite3.connect(DB)

# NBA home-win rate from full 28-team dataset (computed earlier: 116/190)
HWR_NBA = 116/190
HCA_PTS = 12.0 * norm_ppf(HWR_NBA)
print(f"NBA HWR={HWR_NBA:.4f} ({HWR_NBA*100:.1f}%), pinned HCA={HCA_PTS:.2f}pts (sd=12.0)")
print()

# Look up team abbreviations
def abbr_for(team_name):
    r = db.execute("SELECT abbrev FROM team_abbreviations WHERE league='NBA' AND team_name=?", (team_name,)).fetchone()
    return r[0] if r else team_name.split()[-1][:3].upper()

# Run simulation for each Dec 28 NBA game with real team stats
print("=" * 80)
print("REAL NBA SIMULATION — Dec 28, 2026")
print("=" * 80)

results = []

for r in db.execute("""
    SELECT g.game_id, g.away_team, g.home_team,
           tsA.wins, tsA.losses, tsA.points_for, tsA.points_against,
           tsA.off_rating, tsA.def_rating, tsA.pace,
           tsH.wins, tsH.losses, tsH.points_for, tsH.points_against,
           tsH.off_rating, tsH.def_rating, tsH.pace
    FROM games g
    JOIN team_stats tsA ON g.away_team = tsA.team
        AND tsA.league='NBA' AND tsA.source='web_nba_dec2026'
    JOIN team_stats tsH ON g.home_team = tsH.team
        AND tsH.league='NBA' AND tsH.source='web_nba_dec2026'
    WHERE g.date='2026-12-28' AND g.league='NBA'
    ORDER BY g.tip_time
"""):
    (gid, away_name, home_name,
     aw, al, apf, apa, aortg, adrtg, apace,
     hw, hl, hpf, hpa, hortg, hdrtg, hpace) = r

    gp_a = aw + al; gp_h = hw + hl
    away_abbr = abbr_for(away_name)
    home_abbr = abbr_for(home_name)

    # Estimator A: points-differential + pinned HCA
    net_away = (apf - apa) / gp_a
    net_home = (hpf - hpa) / gp_h
    exp_margin_a = (net_home - net_away) / 2.0 + HCA_PTS
    est_a = norm_cdf(exp_margin_a / 12.0)

    # Estimator B: ORTG/DRTG differential + partially-pinned HCA
    margin_b = (hortg - hdrtg) - (aortg - adrtg) + HCA_PTS * 0.75
    est_b = norm_cdf(margin_b / 12.0)

    disagreement = abs(est_a - est_b)
    blend = (est_a + est_b) / 2

    # Market prices
    ticker_home = f"KXNBAGAME-26DEC28{away_abbr}{home_abbr}-{home_abbr}"
    ticker_away = f"KXNBAGAME-26DEC28{away_abbr}{home_abbr}-{away_abbr}"

    mkt_home = db.execute("SELECT yes_bid, yes_ask, last_price, open_interest, close_time FROM markets WHERE ticker=?",
                          (ticker_home,)).fetchone()
    mkt_away = db.execute("SELECT yes_bid, yes_ask, last_price, open_interest, close_time FROM markets WHERE ticker=?",
                          (ticker_away,)).fetchone()

    print(f"\n{gid}")
    print(f"  {away_name} ({aw}-{al}, ORTG={aortg:.1f}, DRTG={adrtg:.1f}) @ {home_name} ({hw}-{hl}, ORTG={hortg:.1f}, DRTG={hdrtg:.1f})")
    print(f"  Net pts: away={net_away:+.1f}/g  home={net_home:+.1f}/g")
    print(f"  Est A (points diff + HCA): {est_a:.4f} (margin {exp_margin_a:+.1f}pts)")
    print(f"  Est B (ORTG/DRTG + 0.75*HCA): {est_b:.4f} (margin {margin_b:+.1f}pts)")
    print(f"  Disagreement |A-B|: {disagreement:.4f}")
    print(f"  Simple blend: {blend:.4f}")

    if mkt_home:
        bid_h, ask_h, last_h, oi_h, close_h = mkt_home
        mid_h = (bid_h + ask_h) / 2
        ev_home_a = est_a - ask_h
        ev_home_b = est_b - ask_h
        ev_home_blend = blend - ask_h
        print(f"  Market HOME ({home_abbr}): bid=${bid_h:.2f} ask=${ask_h:.2f} last=${last_h:.2f} OI={oi_h:.0f} close={close_h}")
        print(f"    EV@ask EstA=${ev_home_a:.4f}  EstB=${ev_home_b:.4f}  Blend=${ev_home_blend:.4f}")

    if mkt_away:
        bid_a, ask_a, last_a, oi_a, close_a = mkt_away
        mid_a = (bid_a + ask_a) / 2
        ev_away_a = (1-est_a) - ask_a
        ev_away_b = (1-est_b) - ask_a
        ev_away_blend = (1-blend) - ask_a
        print(f"  Market AWAY ({away_abbr}): bid=${bid_a:.2f} ask=${ask_a:.2f} last=${last_a:.2f} OI={oi_a:.0f} close={close_a}")
        print(f"    EV@ask EstA=${ev_away_a:.4f}  EstB=${ev_away_b:.4f}  Blend=${ev_away_blend:.4f}")

    results.append({
        "game_id": gid,
        "away": away_name, "home": home_name,
        "away_abbr": away_abbr, "home_abbr": home_abbr,
        "est_a": est_a, "est_b": est_b, "disagreement": disagreement, "blend": blend,
        "mkt_home": mkt_home, "mkt_away": mkt_away,
    })

# Summary: which sides have positive EV?
print("\n" + "=" * 80)
print("POSITIVE EV OPPORTUNITIES (blend model, EV at ask > $0.02)")
print("=" * 80)
for res in results:
    gid = res["game_id"]
    home_abbr = res["home_abbr"]
    away_abbr = res["away_abbr"]

    if res["mkt_home"]:
        ev_h = res["blend"] - res["mkt_home"][1]
        if ev_h > 0.02:
            print(f"  BET HOME {gid}-{home_abbr}: p={res['blend']:.3f} vs ask=${res['mkt_home'][1]:.2f} EV=${ev_h:.4f} |A-B|={res['disagreement']:.3f}")

    if res["mkt_away"]:
        ev_a = (1-res["blend"]) - res["mkt_away"][1]
        if ev_a > 0.02:
            print(f"  BET AWAY {gid}-{away_abbr}: p={(1-res['blend']):.3f} vs ask=${res['mkt_away'][1]:.2f} EV=${ev_a:.4f} |A-B|={res['disagreement']:.3f}")

db.close()
print("\nDone.")
