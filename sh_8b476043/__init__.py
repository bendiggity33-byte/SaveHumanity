"""Session arena/8b476043-savehumanity — isolated read-only research pack.

Daily slate (price USD x seconds-to-close), 10-gate/75% audit, 1-unit
staking standardization audit, valid-tick time-price study, weather
coverage, rankings + open questions. Reads data/savehumanity.db with
SQLite mode=ro; never writes the DB, never places orders.
"""
__all__ = ["core__sh8b476043", "gates_staking__sh8b476043",
           "slate__sh8b476043", "timeprice_weather__sh8b476043",
           "report__sh8b476043"]
