import hashlib
import sqlite3
from types import TracebackType
from typing import Final, Self

from pydantic import TypeAdapter

from job_finder_api.domain.jobs import Job

CREATE_TABLE_SQL: Final = """
CREATE TABLE jobs (
    fingerprint TEXT PRIMARY KEY,
    payload TEXT NOT NULL,
    published_at TEXT
)
"""
INSERT_JOB_SQL: Final = """
INSERT OR IGNORE INTO jobs (fingerprint, payload, published_at)
VALUES (?, ?, ?)
"""
SELECT_LATEST_SQL: Final = """
SELECT payload
FROM jobs
ORDER BY published_at IS NULL, published_at DESC
LIMIT ?
"""
JOB_ADAPTER: Final = TypeAdapter(Job)


class InMemoryJobRepository:
    def __init__(self) -> None:
        self._connection = sqlite3.connect(":memory:")
        self._connection.execute(CREATE_TABLE_SQL)

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def close(self) -> None:
        self._connection.close()

    def add_all(self, jobs: list[Job]) -> None:
        rows = [
            (
                _fingerprint(job),
                job.model_dump_json(),
                job.published_at.isoformat() if job.published_at else None,
            )
            for job in jobs
        ]
        self._connection.executemany(INSERT_JOB_SQL, rows)
        self._connection.commit()

    def latest(self, limit: int) -> list[Job]:
        rows = self._connection.execute(SELECT_LATEST_SQL, (limit,)).fetchall()
        return [JOB_ADAPTER.validate_json(row[0]) for row in rows]


def _fingerprint(job: Job) -> str:
    identity = "|".join(
        (
            job.company.casefold(),
            job.title.casefold(),
            job.location.casefold(),
        )
    )
    return hashlib.sha256(identity.encode()).hexdigest()
