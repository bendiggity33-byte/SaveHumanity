"""Read-only, point-in-time Kalshi DEMO strategy research laboratory.

This package never imports a REST/WebSocket order client and never places an
order.  It replays archived quotes against finalized YES/NO resolutions using
frozen, content-hashed strategy specifications.
"""

__version__ = "1.0.0"
EXECUTION_POLICY = "PAPER_RESEARCH_ONLY_NO_ORDERS"
