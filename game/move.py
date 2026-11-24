"""Move and Wall data classes.

A move is either a PawnMove (row, col) or a WallMove (row, col, orientation).
Wall anchors: r, c in 0..7, orientation H or V (Section 3.3).
"""

from typing import NamedTuple

# Wall orientations
H: str = 'H'
V: str = 'V'


class PawnMove(NamedTuple):
    """A pawn move to cell (row, col)."""
    row: int
    col: int


class WallMove(NamedTuple):
    """A wall placement at intersection (row, col) with given orientation."""
    row: int
    col: int
    orientation: str  # 'H' or 'V'
