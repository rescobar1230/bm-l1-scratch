"""Exception types raised by tally."""


class TallyError(Exception):
    """Base class for every tally error."""


class OutputError(TallyError):
    """The program could not write its output."""
