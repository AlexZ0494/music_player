from dataclasses import dataclass


@dataclass(frozen=True)
class Track:
    id: str
    name: str
    artist: str
    url: str

    @property
    def display_name(self) -> str:
        return f"{self.artist} - {self.name}" if self.artist else self.name