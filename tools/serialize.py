"""State serializer: state <-> compact text (Section 20.6).

Format:
P1: row,col,walls_left
P2: row,col,walls_left
TURN: current_player
STATUS: game_status
PLIES: ply_count
REASON: end_reason (or none)
WALLS: r,c,o;r,c,o;...
"""

from game.state import GameState, STATUS_ONGOING
from game.move import WallMove


def state_to_text(state: GameState) -> str:
    """Serialize GameState to a deterministic, compact multi-line text string."""
    sorted_walls = sorted(state.walls, key=lambda w: (w.row, w.col, w.orientation))
    walls_str = ";".join(f"{w.row},{w.col},{w.orientation}" for w in sorted_walls)
    lines = [
        f"P1: {state.p1_position[0]},{state.p1_position[1]},{state.p1_walls_left}",
        f"P2: {state.p2_position[0]},{state.p2_position[1]},{state.p2_walls_left}",
        f"TURN: {state.current_player}",
        f"STATUS: {state.game_status}",
        f"PLIES: {state.ply_count}",
        f"REASON: {state.end_reason if state.end_reason else 'none'}",
        f"WALLS: {walls_str}",
    ]
    return "\n".join(lines)


def text_to_state(text: str) -> GameState:
    """Deserialize a compact text string back into a GameState."""
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    data = {}
    for line in lines:
        if ":" in line:
            key, val = line.split(":", 1)
            data[key.strip()] = val.strip()

    p1_parts = [int(x) for x in data["P1"].split(",")]
    p2_parts = [int(x) for x in data["P2"].split(",")]

    p1_pos = (p1_parts[0], p1_parts[1])
    p1_walls = p1_parts[2]

    p2_pos = (p2_parts[0], p2_parts[1])
    p2_walls = p2_parts[2]

    turn = int(data["TURN"])
    status = data["STATUS"]
    plies = int(data["PLIES"])
    reason = data["REASON"]
    if reason == "none":
        reason = None

    walls: set[WallMove] = set()
    walls_str = data.get("WALLS", "")
    if walls_str:
        for w_tok in walls_str.split(";"):
            if not w_tok:
                continue
            r, c, o = w_tok.split(",")
            walls.add(WallMove(int(r), int(c), o))

    return GameState(
        p1_position=p1_pos,
        p2_position=p2_pos,
        walls=walls,
        p1_walls_left=p1_walls,
        p2_walls_left=p2_walls,
        current_player=turn,
        game_status=status,
        ply_count=plies,
        end_reason=reason,
    )
