from dataclasses import dataclass, asdict


@dataclass
class Game:
    id: str
    player1_move: str | None = None
    player2_move: str | None = None
    status: str = "waiting"
    winner: str | None = None
    created_at: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Game":
        return cls(**data)
