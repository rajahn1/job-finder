import os
from dataclasses import dataclass
from typing import Final, Self

from job_finder_api.infrastructure.sources import configured_names

DEFAULT_ALLOWED_ORIGINS: Final = "http://localhost:3000"
DEFAULT_GREENHOUSE_BOARDS: Final = "vtex"
DEFAULT_LEVER_SITES: Final = "ciandt,swile,Flex"


@dataclass(frozen=True)
class Settings:
    allowed_origins: tuple[str, ...]
    greenhouse_boards: tuple[str, ...]
    lever_sites: tuple[str, ...]

    @classmethod
    def from_environment(cls) -> Self:
        return cls(
            allowed_origins=configured_names(os.getenv("ALLOWED_ORIGINS", DEFAULT_ALLOWED_ORIGINS)),
            greenhouse_boards=configured_names(
                os.getenv("GREENHOUSE_BOARDS", DEFAULT_GREENHOUSE_BOARDS)
            ),
            lever_sites=configured_names(os.getenv("LEVER_SITES", DEFAULT_LEVER_SITES)),
        )
