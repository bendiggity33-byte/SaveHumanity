# DAILY PARLAYS — players who cleared the line in 9+ of last 10

[
  {
    "name": "Daily parlay \u2014 cleared line 9+ of last 10 (2026-12-25)",
    "legs": [
      {
        "player": "Synthetic Guard A (NY)",
        "prop": "points",
        "line": 24.5
      },
      {
        "player": "Synthetic QB C (CHI)",
        "prop": "passing_yards",
        "line": 225.5
      }
    ],
    "pricing": {
      "p_correlated": 0.4782,
      "p_naive_product": 0.43947,
      "rho": 0.3,
      "n_legs": 2,
      "fair_price_correlated": 0.4782,
      "fair_price_naive": 0.4395,
      "note": "Correlated price is the tradable estimate; naive product shown for comparison only."
    },
    "synthetic_fixture_data": true
  }
]

Prop simulations (Normal vs empirical last-10):

```json
[
  {
    "player": "Synthetic Guard A (NY)",
    "prop": "points",
    "line": 24.5,
    "p_over_normal": 0.684,
    "p_over_empirical_last10": 1.0,
    "cleared_9_of_last_10": true,
    "last10_n": 10,
    "season_mean": 27.4,
    "season_sd": 6.1,
    "normal_empirical_disagreement": 0.31599999999999995,
    "synthetic": true
  },
  {
    "player": "Synthetic Forward B (SA)",
    "prop": "points",
    "line": 28.5,
    "p_over_normal": 0.531,
    "p_over_empirical_last10": 0.6,
    "cleared_9_of_last_10": false,
    "last10_n": 10,
    "season_mean": 28.9,
    "season_sd": 7.4,
    "normal_empirical_disagreement": 0.06899999999999995,
    "synthetic": true
  },
  {
    "player": "Synthetic QB C (CHI)",
    "prop": "passing_yards",
    "line": 225.5,
    "p_over_normal": 0.6425,
    "p_over_empirical_last10": 0.9,
    "cleared_9_of_last_10": true,
    "last10_n": 10,
    "season_mean": 236.0,
    "season_sd": 28.0,
    "normal_empirical_disagreement": 0.25750000000000006,
    "synthetic": true
  }
]
```
