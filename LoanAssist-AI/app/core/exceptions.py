class UnavailableRecord(Exception):
    """Missing records and records owned by other customers are indistinguishable."""


class AgentUnavailable(Exception):
    """The model did not return a usable response."""
