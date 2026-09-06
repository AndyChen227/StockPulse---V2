"""Local storage helpers for raw Stocktwits messages."""

from contextlib import closing
from dataclasses import dataclass
from datetime import date, datetime, timezone
import json
from pathlib import Path
import sqlite3
from typing import Any
from uuid import uuid4

from stockpulse.validation import normalize_created_at, validate_messages
from stockpulse.topics import RepresentativeMessage
from stockpulse.anomaly import AnomalyResult


RUN_ACTIONS = frozenset(
    {"collect", "resume", "analyze", "reanalyze", "topics", "anomalies", "pipeline"}
)
RUN_STATUSES = frozenset({"running", "succeeded", "partial", "failed"})
CURRENT_SCHEMA_VERSION = 7


@dataclass(frozen=True)
class StorageResult:
    """Summary of one database write."""

    inserted: int
    duplicates: int
    affected_dates: tuple[str, ...]


@dataclass(frozen=True)
class PendingMessage:
    """A stored message that has not received an AI sentiment label yet."""

    message_id: int
    body: str
    stocktwits_sentiment: str | None


@dataclass(frozen=True)
class MessageAnalysis:
    """AI sentiment fields ready to be written to one stored message."""

    message_id: int
    sentiment: str
    confidence: float
    model_name: str
    model_revision: str
    raw_label: str
    low_confidence: bool
    confidence_threshold: float
    analysis_version: str


@dataclass(frozen=True)
class TopicCandidate:
    """Analyzed message ready for versioned topic extraction."""

    message_id: int
    body: str
    created_at: str
    ai_sentiment: str
    ai_confidence: float
    user_followers: int | None
    url: str | None


@dataclass(frozen=True)
class MessageTopic:
    """One versioned topic assignment ready for persistence."""

    message_id: int
    topic: str
    score: float
    matched_terms: tuple[str, ...]
    rank: int
    topic_version: str


@dataclass(frozen=True)
class RunResult:
    """Counts and safe outcome details for a completed application run."""

    status: str
    message_count: int = 0
    inserted_count: int = 0
    duplicate_count: int = 0
    analyzed_count: int = 0
    invalid_count: int = 0
    external_run_id: str | None = None
    external_dataset_id: str | None = None
    error_type: str | None = None
    error_message: str | None = None


def save_raw_messages(
    messages: list[dict[str, Any]],
    *,
    symbol: str,
    output_dir: Path = Path("data/raw"),
    collected_at: datetime | None = None,
) -> Path:
    """Save one collection run as readable UTF-8 JSON and return its path."""

    timestamp = collected_at or datetime.now(timezone.utc)
    safe_symbol = symbol.upper().replace(".", "-")
    filename = f"{safe_symbol}_{timestamp:%Y%m%dT%H%M%SZ}.json"

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / filename
    output_path.write_text(
        json.dumps(messages, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return output_path


def store_messages(
    messages: list[dict[str, Any]],
    *,
    database_path: Path = Path("data/stockpulse.db"),
    collected_at: datetime | None = None,
) -> StorageResult:
    """Insert new messages into SQLite and refresh their daily statistics."""

    timestamp = collected_at or datetime.now(timezone.utc)
    collected_at_text = timestamp.isoformat()
    validate_messages(messages)
    database_path.parent.mkdir(parents=True, exist_ok=True)

    inserted = 0
    affected_dates: set[str] = set()

    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _create_schema(connection)

            for index, message in enumerate(messages, start=1):
                created_at = normalize_created_at(message["createdAt"], index=index)
                stat_date = created_at[:10]
                affected_dates.add(stat_date)

                cursor = connection.execute(
                    """
                    INSERT OR IGNORE INTO messages (
                        message_id,
                        body,
                        created_at,
                        stocktwits_sentiment,
                        symbols_json,
                        username,
                        user_followers,
                        url,
                        raw_json,
                        collected_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        int(message["messageId"]),
                        str(message["body"]),
                        created_at,
                        message.get("sentiment"),
                        json.dumps(message.get("symbols", []), ensure_ascii=False),
                        message.get("username"),
                        message.get("userFollowers"),
                        message.get("url"),
                        json.dumps(message, ensure_ascii=False),
                        collected_at_text,
                    ),
                )
                inserted += max(cursor.rowcount, 0)

            for stat_date in affected_dates:
                _refresh_daily_stats(connection, stat_date, collected_at_text)

    return StorageResult(
        inserted=inserted,
        duplicates=len(messages) - inserted,
        affected_dates=tuple(sorted(affected_dates)),
    )


def get_daily_stats(
    *, database_path: Path = Path("data/stockpulse.db")
) -> list[dict[str, Any]]:
    """Return stored daily Stocktwits-label statistics in date order."""

    if not database_path.exists():
        return []

    with closing(sqlite3.connect(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT
                stat_date,
                total_messages,
                bullish_count,
                bearish_count,
                unlabeled_count,
                updated_at
            FROM daily_stats
            ORDER BY stat_date
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_messages(
    *,
    database_path: Path = Path("data/stockpulse.db"),
    limit: int = 51,
    before_created_at: str | None = None,
    before_message_id: int | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    query: str | None = None,
    stocktwits_sentiment: str | None = None,
    ai_sentiment: str | None = None,
    minimum_confidence: float | None = None,
    topic: str | None = None,
    topic_version: str | None = None,
) -> list[dict[str, Any]]:
    """Return a stable newest-first message page with Dashboard filters."""

    if limit <= 0 or limit > 101:
        raise ValueError("Message query limit must be between 1 and 101.")
    if (before_created_at is None) != (before_message_id is None):
        raise ValueError("Message cursor time and ID must be provided together.")
    if before_created_at is not None:
        try:
            cursor_time = datetime.fromisoformat(before_created_at)
        except ValueError as error:
            raise ValueError("Message cursor time must be an ISO timestamp.") from error
        if cursor_time.tzinfo is None or before_message_id is None or before_message_id <= 0:
            raise ValueError("Message cursor must contain an aware time and positive ID.")
    if minimum_confidence is not None and not 0 <= minimum_confidence <= 1:
        raise ValueError("Minimum confidence must be between zero and one.")
    if topic and not topic_version:
        raise ValueError("Topic filtering requires a topic version.")
    try:
        parsed_start = date.fromisoformat(start_date) if start_date else None
        parsed_end = date.fromisoformat(end_date) if end_date else None
    except ValueError as error:
        raise ValueError("Message dates must use YYYY-MM-DD.") from error
    if parsed_start and parsed_end and parsed_start > parsed_end:
        raise ValueError("Message start date cannot be after end date.")
    if not database_path.exists():
        return []

    filters = ["1 = 1"]
    parameters: list[Any] = []
    if before_created_at is not None and before_message_id is not None:
        filters.append("(m.created_at < ? OR (m.created_at = ? AND m.message_id < ?))")
        parameters.extend([before_created_at, before_created_at, before_message_id])
    if start_date:
        filters.append("date(m.created_at) >= date(?)")
        parameters.append(start_date)
    if end_date:
        filters.append("date(m.created_at) <= date(?)")
        parameters.append(end_date)
    if query:
        escaped = _escape_like(query.strip().lower())
        filters.append(
            "(LOWER(m.body) LIKE ? ESCAPE '\\' "
            "OR LOWER(COALESCE(m.username, '')) LIKE ? ESCAPE '\\')"
        )
        parameters.extend([f"%{escaped}%", f"%{escaped}%"])
    if stocktwits_sentiment:
        filters.append("LOWER(m.stocktwits_sentiment) = LOWER(?)")
        parameters.append(stocktwits_sentiment)
    if ai_sentiment:
        filters.append("LOWER(m.ai_sentiment) = LOWER(?)")
        parameters.append(ai_sentiment)
    if minimum_confidence is not None:
        filters.append("m.ai_confidence >= ?")
        parameters.append(minimum_confidence)
    if topic:
        filters.append(
            "EXISTS (SELECT 1 FROM message_topics selected_topic "
            "WHERE selected_topic.message_id = m.message_id "
            "AND selected_topic.topic = ? AND selected_topic.topic_version = ?)"
        )
        parameters.extend([topic, topic_version])
    parameters.append(limit)

    with closing(sqlite3.connect(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        with connection:
            _create_schema(connection)
        rows = connection.execute(
            f"""
            SELECT m.message_id, m.body, m.created_at,
                   m.stocktwits_sentiment, m.username, m.user_followers, m.url,
                   m.ai_sentiment, m.ai_confidence, m.ai_low_confidence,
                   m.ai_model, m.ai_model_revision, m.analysis_version,
                   m.analyzed_at
            FROM messages m
            WHERE {' AND '.join(filters)}
            ORDER BY m.created_at DESC, m.message_id DESC
            LIMIT ?
            """,
            parameters,
        ).fetchall()
        messages = [dict(row) for row in rows]
        if messages and topic_version:
            message_ids = [int(item["message_id"]) for item in messages]
            placeholders = ",".join("?" for _ in message_ids)
            topic_rows = connection.execute(
                f"""
                SELECT message_id, topic, score, rank
                FROM message_topics
                WHERE topic_version = ? AND message_id IN ({placeholders})
                ORDER BY message_id, rank, topic
                """,
                [topic_version, *message_ids],
            ).fetchall()
            topics_by_message: dict[int, list[dict[str, Any]]] = {}
            for row in topic_rows:
                topics_by_message.setdefault(int(row["message_id"]), []).append(
                    {
                        "topic": row["topic"],
                        "score": row["score"],
                        "rank": row["rank"],
                    }
                )
            for message in messages:
                message["topics"] = topics_by_message.get(
                    int(message["message_id"]), []
                )
        else:
            for message in messages:
                message["topics"] = []
    return messages


def get_unanalyzed_messages(
    *,
    database_path: Path = Path("data/stockpulse.db"),
    limit: int = 100,
    analysis_version: str,
    reanalyze: bool = False,
) -> list[PendingMessage]:
    """Return messages missing the requested analysis version."""

    if limit <= 0:
        raise ValueError("Analysis limit must be greater than zero.")
    if not database_path.exists():
        return []

    with closing(sqlite3.connect(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        with connection:
            _create_schema(connection)
        where_clause = "1 = 1" if reanalyze else (
            "ai_sentiment IS NULL OR analysis_version IS NULL "
            "OR analysis_version != ?"
        )
        parameters: tuple[Any, ...]
        if reanalyze:
            parameters = (limit,)
        else:
            parameters = (analysis_version, limit)
        rows = connection.execute(
            f"""
            SELECT message_id, body, stocktwits_sentiment
            FROM messages
            WHERE {where_clause}
            ORDER BY created_at, message_id
            LIMIT ?
            """,
            parameters,
        ).fetchall()

    return [
        PendingMessage(
            message_id=int(row["message_id"]),
            body=str(row["body"]),
            stocktwits_sentiment=row["stocktwits_sentiment"],
        )
        for row in rows
    ]


def store_message_analyses(
    analyses: list[MessageAnalysis],
    *,
    database_path: Path = Path("data/stockpulse.db"),
    analyzed_at: datetime | None = None,
    overwrite: bool = False,
) -> int:
    """Save AI results, replacing only outdated versions unless requested."""

    if not analyses:
        return 0
    if not database_path.exists():
        raise ValueError(f"Database does not exist: {database_path}")

    timestamp = analyzed_at or datetime.now(timezone.utc)
    updated = 0
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _create_schema(connection)
            affected_versions: set[str] = set()
            for analysis in analyses:
                update_guard = "" if overwrite else (
                    "AND (ai_sentiment IS NULL OR analysis_version IS NULL "
                    "OR analysis_version != ?)"
                )
                parameters: tuple[Any, ...] = (
                    analysis.sentiment,
                    analysis.confidence,
                    analysis.model_name,
                    analysis.model_revision,
                    analysis.raw_label,
                    int(analysis.low_confidence),
                    analysis.confidence_threshold,
                    analysis.analysis_version,
                    timestamp.isoformat(),
                    analysis.message_id,
                )
                if not overwrite:
                    parameters += (analysis.analysis_version,)
                cursor = connection.execute(
                    f"""
                    UPDATE messages
                    SET
                        ai_sentiment = ?,
                        ai_confidence = ?,
                        ai_model = ?,
                        ai_model_revision = ?,
                        ai_raw_label = ?,
                        ai_low_confidence = ?,
                        ai_confidence_threshold = ?,
                        analysis_version = ?,
                        analyzed_at = ?
                    WHERE message_id = ? {update_guard}
                    """,
                    parameters,
                )
                updated += max(cursor.rowcount, 0)
                if cursor.rowcount > 0:
                    affected_versions.add(analysis.analysis_version)

            for analysis_version in affected_versions:
                stat_dates = connection.execute(
                    """
                    SELECT DISTINCT SUBSTR(created_at, 1, 10)
                    FROM messages
                    WHERE analysis_version = ?
                    """,
                    (analysis_version,),
                ).fetchall()
                for row in stat_dates:
                    _refresh_ai_daily_metrics(
                        connection,
                        str(row[0]),
                        analysis_version,
                        timestamp.isoformat(),
                    )
    return updated


def get_ai_daily_stats(
    *,
    database_path: Path = Path("data/stockpulse.db"),
    analysis_version: str | None = None,
) -> list[dict[str, Any]]:
    """Return daily AI sentiment counts and author-label agreement."""

    if not database_path.exists():
        return []

    with closing(sqlite3.connect(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        with connection:
            _create_schema(connection)
            _backfill_ai_daily_metrics(
                connection,
                analysis_version=analysis_version,
                updated_at=datetime.now(timezone.utc).isoformat(),
            )
        version_filter = "" if analysis_version is None else "AND analysis_version = ?"
        parameters: tuple[Any, ...] = (
            () if analysis_version is None else (analysis_version,)
        )
        rows = connection.execute(
            f"""
            SELECT
                stat_date,
                analyzed_count,
                bullish_count,
                neutral_count,
                bearish_count,
                average_confidence,
                low_confidence_count,
                author_labeled_count,
                agreement_count,
                sentiment_score,
                analysis_version,
                updated_at
            FROM daily_metrics
            WHERE 1 = 1 {version_filter}
            ORDER BY stat_date
            """,
            parameters,
        ).fetchall()

    return [dict(row) for row in rows]


def get_topic_candidates(
    *,
    database_path: Path = Path("data/stockpulse.db"),
    topic_version: str,
    analysis_version: str,
    limit: int = 100,
    reanalyze: bool = False,
) -> list[TopicCandidate]:
    """Return sentiment-analyzed messages missing the requested topic version."""

    if limit <= 0:
        raise ValueError("Topic analysis limit must be greater than zero.")
    if not database_path.exists():
        return []
    version_clause = "" if reanalyze else (
        "AND NOT EXISTS (SELECT 1 FROM message_topics mt "
        "WHERE mt.message_id = messages.message_id AND mt.topic_version = ?)"
    )
    parameters: tuple[Any, ...]
    if reanalyze:
        parameters = (analysis_version, limit)
    else:
        parameters = (analysis_version, topic_version, limit)

    with closing(sqlite3.connect(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        with connection:
            _create_schema(connection)
        rows = connection.execute(
            f"""
            SELECT message_id, body, created_at, ai_sentiment, ai_confidence,
                   user_followers, url
            FROM messages
            WHERE ai_sentiment IS NOT NULL
                AND analysis_version = ?
                {version_clause}
            ORDER BY created_at, message_id
            LIMIT ?
            """,
            parameters,
        ).fetchall()
    return [
        TopicCandidate(
            message_id=int(row["message_id"]),
            body=str(row["body"]),
            created_at=str(row["created_at"]),
            ai_sentiment=str(row["ai_sentiment"]),
            ai_confidence=float(row["ai_confidence"]),
            user_followers=row["user_followers"],
            url=row["url"],
        )
        for row in rows
    ]


def store_message_topics(
    topics: list[MessageTopic],
    *,
    database_path: Path = Path("data/stockpulse.db"),
    analyzed_at: datetime | None = None,
    overwrite: bool = False,
) -> int:
    """Persist versioned multi-label topic assignments idempotently."""

    if not topics:
        return 0
    if not database_path.exists():
        raise ValueError(f"Database does not exist: {database_path}")
    for topic in topics:
        if not topic.topic.strip() or not topic.topic_version.strip():
            raise ValueError("Topic and topic version cannot be empty.")
        if not 0 <= topic.score <= 1 or topic.rank <= 0:
            raise ValueError("Topic score or rank is invalid.")

    timestamp = analyzed_at or datetime.now(timezone.utc)
    updated = 0
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _create_schema(connection)
            if overwrite:
                keys = {(topic.message_id, topic.topic_version) for topic in topics}
                connection.executemany(
                    "DELETE FROM message_topics WHERE message_id = ? AND topic_version = ?",
                    sorted(keys),
                )
            for topic in topics:
                cursor = connection.execute(
                    """
                    INSERT OR IGNORE INTO message_topics (
                        message_id, topic, score, matched_terms_json,
                        rank, topic_version, analyzed_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        topic.message_id,
                        topic.topic,
                        topic.score,
                        json.dumps(topic.matched_terms, ensure_ascii=False),
                        topic.rank,
                        topic.topic_version,
                        timestamp.isoformat(),
                    ),
                )
                updated += max(cursor.rowcount, 0)
    return updated


def get_topic_summary(
    *,
    database_path: Path = Path("data/stockpulse.db"),
    topic_version: str,
) -> list[dict[str, Any]]:
    """Return topic counts and average scores for Dashboard summaries."""

    if not database_path.exists():
        return []
    with closing(sqlite3.connect(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        with connection:
            _create_schema(connection)
        rows = connection.execute(
            """
            SELECT topic, COUNT(DISTINCT message_id) AS message_count,
                   ROUND(AVG(score), 4) AS average_score
            FROM message_topics
            WHERE topic_version = ?
            GROUP BY topic
            ORDER BY message_count DESC, average_score DESC, topic
            """,
            (topic_version,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_topic_daily_stats(
    *,
    database_path: Path = Path("data/stockpulse.db"),
    topic_version: str,
    start_date: str | None = None,
    end_date: str | None = None,
) -> list[dict[str, Any]]:
    """Return UTC date-bucketed topic and sentiment metrics for charts."""

    try:
        parsed_start = date.fromisoformat(start_date) if start_date else None
        parsed_end = date.fromisoformat(end_date) if end_date else None
    except ValueError as error:
        raise ValueError("Topic history dates must use YYYY-MM-DD.") from error
    if parsed_start and parsed_end and parsed_start > parsed_end:
        raise ValueError("Topic history start date cannot be after end date.")
    if not database_path.exists():
        return []

    filters = ["mt.topic_version = ?"]
    parameters: list[Any] = [topic_version]
    if start_date:
        filters.append("date(m.created_at) >= date(?)")
        parameters.append(start_date)
    if end_date:
        filters.append("date(m.created_at) <= date(?)")
        parameters.append(end_date)

    with closing(sqlite3.connect(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        with connection:
            _create_schema(connection)
        rows = connection.execute(
            f"""
            SELECT date(m.created_at) AS stat_date, mt.topic,
                   COUNT(DISTINCT m.message_id) AS message_count,
                   SUM(CASE WHEN m.ai_sentiment = 'Bullish' THEN 1 ELSE 0 END)
                       AS bullish_count,
                   SUM(CASE WHEN m.ai_sentiment = 'Neutral' THEN 1 ELSE 0 END)
                       AS neutral_count,
                   SUM(CASE WHEN m.ai_sentiment = 'Bearish' THEN 1 ELSE 0 END)
                       AS bearish_count,
                   ROUND(AVG(m.ai_confidence), 4) AS average_confidence,
                   ROUND(AVG(mt.score), 4) AS average_topic_score,
                   ROUND(AVG(CASE m.ai_sentiment
                       WHEN 'Bullish' THEN 1.0
                       WHEN 'Bearish' THEN -1.0
                       ELSE 0.0 END), 4) AS sentiment_score
            FROM message_topics mt
            JOIN messages m ON m.message_id = mt.message_id
            WHERE {' AND '.join(filters)}
            GROUP BY date(m.created_at), mt.topic
            ORDER BY stat_date, mt.topic
            """,
            parameters,
        ).fetchall()
    return [dict(row) for row in rows]


def store_anomaly_results(
    results: list[AnomalyResult],
    *,
    database_path: Path = Path("data/stockpulse.db"),
    created_at: datetime | None = None,
) -> int:
    """Persist anomaly evaluations once per date and version fingerprint."""

    if not results:
        return 0
    timestamp = (created_at or datetime.now(timezone.utc)).isoformat()
    database_path.parent.mkdir(parents=True, exist_ok=True)
    inserted = 0
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _create_schema(connection)
            for result in results:
                cursor = connection.execute(
                    """
                    INSERT INTO anomaly_results (
                        fingerprint, stat_date, analysis_version,
                        detector_version, topic_version, status, severity, signals_json,
                        explanation, history_days, baseline_start_date,
                        baseline_end_date, current_messages, baseline_messages,
                        volume_ratio, current_sentiment, baseline_sentiment,
                        sentiment_shift, shifted_topic, current_topic_share,
                        baseline_topic_share, topic_share_shift, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(fingerprint) DO NOTHING
                    """,
                    (
                        result.fingerprint,
                        result.stat_date,
                        result.analysis_version,
                        result.detector_version,
                        result.topic_version,
                        result.status,
                        result.severity,
                        json.dumps(result.signals),
                        result.explanation,
                        result.history_days,
                        result.baseline_start_date,
                        result.baseline_end_date,
                        result.current_messages,
                        result.baseline_messages,
                        result.volume_ratio,
                        result.current_sentiment,
                        result.baseline_sentiment,
                        result.sentiment_shift,
                        result.shifted_topic,
                        result.current_topic_share,
                        result.baseline_topic_share,
                        result.topic_share_shift,
                        timestamp,
                    ),
                )
                inserted += max(cursor.rowcount, 0)
    return inserted


def get_anomaly_history(
    *,
    database_path: Path = Path("data/stockpulse.db"),
    analysis_version: str | None = None,
    detector_version: str | None = None,
    anomalies_only: bool = False,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    """Return bounded anomaly evaluation history for the future API."""

    if limit <= 0 or limit > 500:
        raise ValueError("Anomaly history limit must be between 1 and 500.")
    if not database_path.exists():
        return []
    filters = ["1 = 1"]
    parameters: list[Any] = []
    if analysis_version:
        filters.append("analysis_version = ?")
        parameters.append(analysis_version)
    if detector_version:
        filters.append("detector_version = ?")
        parameters.append(detector_version)
    if anomalies_only:
        filters.append("status = 'anomaly'")
    if start_date:
        filters.append("stat_date >= ?")
        parameters.append(start_date)
    if end_date:
        filters.append("stat_date <= ?")
        parameters.append(end_date)
    parameters.append(limit)
    with closing(sqlite3.connect(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        with connection:
            _create_schema(connection)
        rows = connection.execute(
            f"""
            SELECT * FROM anomaly_results
            WHERE {' AND '.join(filters)}
            ORDER BY stat_date DESC, created_at DESC, fingerprint DESC
            LIMIT ?
            """,
            parameters,
        ).fetchall()
    history = [dict(row) for row in rows]
    for item in history:
        item["signals"] = tuple(json.loads(item.pop("signals_json")))
    return history


def get_representative_candidates(
    *,
    database_path: Path = Path("data/stockpulse.db"),
    topic: str,
    topic_version: str,
    limit: int = 100,
) -> list[RepresentativeMessage]:
    """Return bounded source-linked candidates for deterministic ranking."""

    if limit <= 0 or limit > 500:
        raise ValueError("Representative candidate limit must be between 1 and 500.")
    if not database_path.exists():
        return []
    with closing(sqlite3.connect(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        with connection:
            _create_schema(connection)
        rows = connection.execute(
            """
            SELECT m.message_id, m.body, mt.topic, mt.score AS topic_score,
                   m.ai_sentiment, m.ai_confidence, m.user_followers,
                   m.created_at, m.url, m.username
            FROM message_topics mt
            JOIN messages m ON m.message_id = mt.message_id
            WHERE mt.topic = ? AND mt.topic_version = ?
            ORDER BY m.created_at DESC, m.message_id DESC
            LIMIT ?
            """,
            (topic, topic_version, limit),
        ).fetchall()
    return [
        RepresentativeMessage(
            message_id=int(row["message_id"]),
            body=str(row["body"]),
            topic=str(row["topic"]),
            topic_score=float(row["topic_score"]),
            ai_sentiment=str(row["ai_sentiment"]),
            ai_confidence=float(row["ai_confidence"]),
            user_followers=row["user_followers"],
            created_at=str(row["created_at"]),
            url=row["url"],
            username=row["username"],
        )
        for row in rows
    ]


def start_run(
    action: str,
    *,
    database_path: Path = Path("data/stockpulse.db"),
    symbol: str,
    analysis_version: str | None = None,
    external_run_id: str | None = None,
    max_messages: int | None = None,
    max_total_charge_usd: str | None = None,
    retry_of_run_id: str | None = None,
    started_at: datetime | None = None,
) -> str:
    """Create a durable running record and return its application run ID."""

    if action not in RUN_ACTIONS:
        raise ValueError(f"Unsupported run action: {action}")
    if max_messages is not None and max_messages <= 0:
        raise ValueError("Run message limit must be greater than zero.")

    timestamp = started_at or datetime.now(timezone.utc)
    run_id = uuid4().hex
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _create_schema(connection)
            connection.execute(
                """
                INSERT INTO runs (
                    run_id, action, status, symbol, analysis_version,
                    external_run_id, started_at, max_messages,
                    max_total_charge_usd, retry_of_run_id
                ) VALUES (?, ?, 'running', ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    action,
                    symbol,
                    analysis_version,
                    external_run_id,
                    timestamp.isoformat(),
                    max_messages,
                    max_total_charge_usd,
                    retry_of_run_id,
                ),
            )
    return run_id


def finish_run(
    run_id: str,
    result: RunResult,
    *,
    database_path: Path = Path("data/stockpulse.db"),
    finished_at: datetime | None = None,
) -> None:
    """Finish one running record without allowing a second terminal update."""

    if result.status not in RUN_STATUSES - {"running"}:
        raise ValueError("Run result status must be succeeded, partial, or failed.")
    counts = (
        result.message_count,
        result.inserted_count,
        result.duplicate_count,
        result.analyzed_count,
        result.invalid_count,
    )
    if any(count < 0 for count in counts):
        raise ValueError("Run result counts cannot be negative.")
    if not database_path.exists():
        raise ValueError(f"Database does not exist: {database_path}")

    timestamp = finished_at or datetime.now(timezone.utc)
    error_message = _clean_error_message(result.error_message)
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _create_schema(connection)
            cursor = connection.execute(
                """
                UPDATE runs
                SET
                    status = ?,
                    finished_at = ?,
                    message_count = ?,
                    inserted_count = ?,
                    duplicate_count = ?,
                    analyzed_count = ?,
                    invalid_count = ?,
                    external_run_id = COALESCE(?, external_run_id),
                    external_dataset_id = COALESCE(?, external_dataset_id),
                    error_type = ?,
                    error_message = ?
                WHERE run_id = ? AND status = 'running'
                """,
                (
                    result.status,
                    timestamp.isoformat(),
                    *counts,
                    result.external_run_id,
                    result.external_dataset_id,
                    result.error_type,
                    error_message,
                    run_id,
                ),
            )
            if cursor.rowcount != 1:
                raise ValueError(f"Run is missing or already finished: {run_id}")


def claim_notification(
    dedupe_key: str,
    kind: str,
    *,
    run_id: str | None = None,
    database_path: Path = Path("data/stockpulse.db"),
    claimed_at: datetime | None = None,
) -> bool:
    """Claim one notification key, allowing a previously failed send to retry."""

    if not dedupe_key.strip() or not kind.strip():
        raise ValueError("Notification key and kind cannot be empty.")
    timestamp = (claimed_at or datetime.now(timezone.utc)).isoformat()
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _create_schema(connection)
            cursor = connection.execute(
                """
                INSERT INTO notification_deliveries (
                    dedupe_key, kind, status, run_id, claimed_at
                ) VALUES (?, ?, 'pending', ?, ?)
                ON CONFLICT(dedupe_key) DO UPDATE SET
                    kind = excluded.kind,
                    status = 'pending',
                    run_id = excluded.run_id,
                    claimed_at = excluded.claimed_at,
                    error_message = NULL
                WHERE notification_deliveries.status = 'failed'
                """,
                (dedupe_key, kind, run_id, timestamp),
            )
    return cursor.rowcount == 1


def finish_notification(
    dedupe_key: str,
    *,
    delivered: bool,
    error_message: str | None = None,
    database_path: Path = Path("data/stockpulse.db"),
    finished_at: datetime | None = None,
) -> None:
    """Mark a claimed notification delivered or retryable after failure."""

    timestamp = (finished_at or datetime.now(timezone.utc)).isoformat()
    cleaned_error = _clean_error_message(error_message)
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _create_schema(connection)
            cursor = connection.execute(
                """
                UPDATE notification_deliveries
                SET status = ?, sent_at = ?, error_message = ?
                WHERE dedupe_key = ? AND status = 'pending'
                """,
                (
                    "delivered" if delivered else "failed",
                    timestamp if delivered else None,
                    None if delivered else cleaned_error,
                    dedupe_key,
                ),
            )
    if cursor.rowcount != 1:
        raise ValueError(f"Notification is missing or already finished: {dedupe_key}")


def get_run_history(
    *,
    database_path: Path = Path("data/stockpulse.db"),
    limit: int = 20,
    status: str | None = None,
    action: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> list[dict[str, Any]]:
    """Return recent durable run records newest first."""

    if limit <= 0 or limit > 500:
        raise ValueError("Run history limit must be between 1 and 500.")
    if not database_path.exists():
        return []

    try:
        parsed_start = date.fromisoformat(start_date) if start_date else None
        parsed_end = date.fromisoformat(end_date) if end_date else None
    except ValueError as error:
        raise ValueError("Run history dates must use YYYY-MM-DD.") from error
    if parsed_start and parsed_end and parsed_start > parsed_end:
        raise ValueError("Run history start date cannot be after end date.")
    if status and status not in RUN_STATUSES:
        raise ValueError(f"Unsupported run status: {status}")
    if action and action not in RUN_ACTIONS:
        raise ValueError(f"Unsupported run action: {action}")

    filters = ["1 = 1"]
    parameters: list[Any] = []
    if status:
        filters.append("status = ?")
        parameters.append(status)
    if action:
        filters.append("action = ?")
        parameters.append(action)
    if start_date:
        filters.append("date(started_at) >= date(?)")
        parameters.append(start_date)
    if end_date:
        filters.append("date(started_at) <= date(?)")
        parameters.append(end_date)
    parameters.append(limit)

    with closing(sqlite3.connect(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        with connection:
            _create_schema(connection)
        rows = connection.execute(
            f"""
            SELECT
                run_id, action, status, symbol, analysis_version,
                external_run_id, started_at, finished_at,
                message_count, inserted_count, duplicate_count,
                analyzed_count, invalid_count, external_dataset_id,
                max_messages, max_total_charge_usd, retry_of_run_id,
                error_type, error_message
            FROM runs
            WHERE {' AND '.join(filters)}
            ORDER BY started_at DESC, run_id DESC
            LIMIT ?
            """,
            parameters,
        ).fetchall()
    return [dict(row) for row in rows]


def get_run(
    run_id: str,
    *,
    database_path: Path = Path("data/stockpulse.db"),
) -> dict[str, Any] | None:
    """Return one complete run record by application run ID."""

    if not database_path.exists():
        return None
    with closing(sqlite3.connect(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        with connection:
            _create_schema(connection)
        row = connection.execute(
            "SELECT * FROM runs WHERE run_id = ?",
            (run_id,),
        ).fetchone()
    return dict(row) if row else None


def check_database_ready(
    *, database_path: Path = Path("data/stockpulse.db")
) -> bool:
    """Confirm the configured SQLite database exists and its schema is readable."""

    if not database_path.exists():
        return False
    try:
        with closing(sqlite3.connect(database_path)) as connection:
            with connection:
                _create_schema(connection)
            connection.execute("SELECT 1").fetchone()
    except (sqlite3.Error, ValueError):
        return False
    return True


def _create_schema(connection: sqlite3.Connection) -> None:
    """Create the schema and migrate older StockPulse databases in place."""

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            applied_at TEXT NOT NULL
        )
        """
    )
    latest_version = connection.execute(
        "SELECT COALESCE(MAX(version), 0) FROM schema_migrations"
    ).fetchone()[0]
    if latest_version > CURRENT_SCHEMA_VERSION:
        raise ValueError(
            "Database schema is newer than this StockPulse version supports."
        )

    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS messages (
            message_id INTEGER PRIMARY KEY,
            body TEXT NOT NULL,
            created_at TEXT NOT NULL,
            stocktwits_sentiment TEXT,
            symbols_json TEXT NOT NULL,
            username TEXT,
            user_followers INTEGER,
            url TEXT,
            raw_json TEXT NOT NULL,
            collected_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_messages_created_at
            ON messages(created_at);

        CREATE TABLE IF NOT EXISTS daily_stats (
            stat_date TEXT PRIMARY KEY,
            total_messages INTEGER NOT NULL,
            bullish_count INTEGER NOT NULL,
            bearish_count INTEGER NOT NULL,
            unlabeled_count INTEGER NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS daily_metrics (
            stat_date TEXT NOT NULL,
            analysis_version TEXT NOT NULL,
            analyzed_count INTEGER NOT NULL,
            bullish_count INTEGER NOT NULL,
            neutral_count INTEGER NOT NULL,
            bearish_count INTEGER NOT NULL,
            average_confidence REAL NOT NULL,
            low_confidence_count INTEGER NOT NULL,
            author_labeled_count INTEGER NOT NULL,
            agreement_count INTEGER NOT NULL,
            sentiment_score REAL NOT NULL,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (stat_date, analysis_version)
        );

        CREATE TABLE IF NOT EXISTS runs (
            run_id TEXT PRIMARY KEY,
            action TEXT NOT NULL,
            status TEXT NOT NULL,
            symbol TEXT NOT NULL,
            analysis_version TEXT,
            external_run_id TEXT,
            started_at TEXT NOT NULL,
            finished_at TEXT,
            message_count INTEGER NOT NULL DEFAULT 0,
            inserted_count INTEGER NOT NULL DEFAULT 0,
            duplicate_count INTEGER NOT NULL DEFAULT 0,
            analyzed_count INTEGER NOT NULL DEFAULT 0,
            invalid_count INTEGER NOT NULL DEFAULT 0,
            external_dataset_id TEXT,
            max_messages INTEGER,
            max_total_charge_usd TEXT,
            retry_of_run_id TEXT,
            error_type TEXT,
            error_message TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_runs_started_at
            ON runs(started_at DESC);

        CREATE TABLE IF NOT EXISTS message_topics (
            message_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            score REAL NOT NULL,
            matched_terms_json TEXT NOT NULL,
            rank INTEGER NOT NULL,
            topic_version TEXT NOT NULL,
            analyzed_at TEXT NOT NULL,
            PRIMARY KEY (message_id, topic_version, topic),
            FOREIGN KEY (message_id) REFERENCES messages(message_id)
        );

        CREATE INDEX IF NOT EXISTS idx_message_topics_version_topic
            ON message_topics(topic_version, topic, rank);

        CREATE TABLE IF NOT EXISTS anomaly_results (
            fingerprint TEXT PRIMARY KEY,
            stat_date TEXT NOT NULL,
            analysis_version TEXT NOT NULL,
            detector_version TEXT NOT NULL,
            topic_version TEXT,
            status TEXT NOT NULL,
            severity TEXT NOT NULL,
            signals_json TEXT NOT NULL,
            explanation TEXT NOT NULL,
            history_days INTEGER NOT NULL,
            baseline_start_date TEXT,
            baseline_end_date TEXT,
            current_messages INTEGER NOT NULL,
            baseline_messages REAL,
            volume_ratio REAL,
            current_sentiment REAL NOT NULL,
            baseline_sentiment REAL,
            sentiment_shift REAL,
            shifted_topic TEXT,
            current_topic_share REAL,
            baseline_topic_share REAL,
            topic_share_shift REAL,
            created_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_anomaly_results_date
            ON anomaly_results(stat_date DESC, status);

        CREATE TABLE IF NOT EXISTS notification_deliveries (
            dedupe_key TEXT PRIMARY KEY,
            kind TEXT NOT NULL,
            status TEXT NOT NULL,
            run_id TEXT,
            claimed_at TEXT NOT NULL,
            sent_at TEXT,
            error_message TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_notification_deliveries_status
            ON notification_deliveries(status, claimed_at);

        """
    )

    existing_columns = {
        str(row[1]) for row in connection.execute("PRAGMA table_info(messages)")
    }
    migrations = {
        "ai_sentiment": "TEXT",
        "ai_confidence": "REAL",
        "ai_model": "TEXT",
        "ai_model_revision": "TEXT",
        "ai_raw_label": "TEXT",
        "ai_low_confidence": "INTEGER",
        "ai_confidence_threshold": "REAL",
        "analysis_version": "TEXT",
        "analyzed_at": "TEXT",
    }
    for column_name, column_type in migrations.items():
        if column_name not in existing_columns:
            connection.execute(
                f"ALTER TABLE messages ADD COLUMN {column_name} {column_type}"
            )

    existing_run_columns = {
        str(row[1]) for row in connection.execute("PRAGMA table_info(runs)")
    }
    run_migrations = {
        "invalid_count": "INTEGER NOT NULL DEFAULT 0",
        "external_dataset_id": "TEXT",
        "max_messages": "INTEGER",
        "max_total_charge_usd": "TEXT",
        "retry_of_run_id": "TEXT",
    }
    for column_name, column_type in run_migrations.items():
        if column_name not in existing_run_columns:
            connection.execute(
                f"ALTER TABLE runs ADD COLUMN {column_name} {column_type}"
            )

    existing_anomaly_columns = {
        str(row[1])
        for row in connection.execute("PRAGMA table_info(anomaly_results)")
    }
    anomaly_migrations = {
        "topic_version": "TEXT",
        "shifted_topic": "TEXT",
        "current_topic_share": "REAL",
        "baseline_topic_share": "REAL",
        "topic_share_shift": "REAL",
    }
    for column_name, column_type in anomaly_migrations.items():
        if column_name not in existing_anomaly_columns:
            connection.execute(
                f"ALTER TABLE anomaly_results ADD COLUMN {column_name} {column_type}"
            )

    applied_at = datetime.now(timezone.utc).isoformat()
    connection.executemany(
        """
        INSERT OR IGNORE INTO schema_migrations (version, name, applied_at)
        VALUES (?, ?, ?)
        """,
        (
            (1, "foundation_and_sentiment", applied_at),
            (2, "run_history_and_daily_metrics", applied_at),
            (3, "run_limits_and_external_metadata", applied_at),
            (4, "versioned_message_topics", applied_at),
            (5, "versioned_anomaly_results", applied_at),
            (6, "anomaly_topic_shift_metrics", applied_at),
            (7, "notification_delivery_deduplication", applied_at),
        ),
    )


def _refresh_daily_stats(
    connection: sqlite3.Connection, stat_date: str, updated_at: str
) -> None:
    """Recalculate one day's counts from deduplicated source messages."""

    connection.execute(
        """
        INSERT INTO daily_stats (
            stat_date,
            total_messages,
            bullish_count,
            bearish_count,
            unlabeled_count,
            updated_at
        )
        SELECT
            ?,
            COUNT(*),
            SUM(CASE WHEN LOWER(stocktwits_sentiment) = 'bullish' THEN 1 ELSE 0 END),
            SUM(CASE WHEN LOWER(stocktwits_sentiment) = 'bearish' THEN 1 ELSE 0 END),
            SUM(CASE WHEN stocktwits_sentiment IS NULL OR stocktwits_sentiment = '' THEN 1 ELSE 0 END),
            ?
        FROM messages
        WHERE SUBSTR(created_at, 1, 10) = ?
        ON CONFLICT(stat_date) DO UPDATE SET
            total_messages = excluded.total_messages,
            bullish_count = excluded.bullish_count,
            bearish_count = excluded.bearish_count,
            unlabeled_count = excluded.unlabeled_count,
            updated_at = excluded.updated_at
        """,
        (stat_date, updated_at, stat_date),
    )


def _refresh_ai_daily_metrics(
    connection: sqlite3.Connection,
    stat_date: str,
    analysis_version: str,
    updated_at: str,
) -> None:
    """Materialize one day's dashboard-ready AI metrics for one version."""

    connection.execute(
        """
        INSERT INTO daily_metrics (
            stat_date, analysis_version, analyzed_count,
            bullish_count, neutral_count, bearish_count,
            average_confidence, low_confidence_count,
            author_labeled_count, agreement_count,
            sentiment_score, updated_at
        )
        SELECT
            ?,
            ?,
            COUNT(*),
            SUM(CASE WHEN ai_sentiment = 'Bullish' THEN 1 ELSE 0 END),
            SUM(CASE WHEN ai_sentiment = 'Neutral' THEN 1 ELSE 0 END),
            SUM(CASE WHEN ai_sentiment = 'Bearish' THEN 1 ELSE 0 END),
            ROUND(AVG(ai_confidence), 4),
            SUM(CASE WHEN ai_low_confidence = 1 THEN 1 ELSE 0 END),
            SUM(CASE WHEN stocktwits_sentiment IS NOT NULL
                     AND stocktwits_sentiment != '' THEN 1 ELSE 0 END),
            SUM(CASE WHEN LOWER(stocktwits_sentiment) = LOWER(ai_sentiment)
                     THEN 1 ELSE 0 END),
            ROUND(
                CAST(SUM(CASE WHEN ai_sentiment = 'Bullish' THEN 1 ELSE 0 END)
                    - SUM(CASE WHEN ai_sentiment = 'Bearish' THEN 1 ELSE 0 END)
                    AS REAL) / COUNT(*),
                4
            ),
            ?
        FROM messages
        WHERE SUBSTR(created_at, 1, 10) = ?
            AND analysis_version = ?
        ON CONFLICT(stat_date, analysis_version) DO UPDATE SET
            analyzed_count = excluded.analyzed_count,
            bullish_count = excluded.bullish_count,
            neutral_count = excluded.neutral_count,
            bearish_count = excluded.bearish_count,
            average_confidence = excluded.average_confidence,
            low_confidence_count = excluded.low_confidence_count,
            author_labeled_count = excluded.author_labeled_count,
            agreement_count = excluded.agreement_count,
            sentiment_score = excluded.sentiment_score,
            updated_at = excluded.updated_at
        """,
        (stat_date, analysis_version, updated_at, stat_date, analysis_version),
    )


def _backfill_ai_daily_metrics(
    connection: sqlite3.Connection,
    *,
    analysis_version: str | None,
    updated_at: str,
) -> None:
    """Populate missing dashboard metrics from already-analyzed messages."""

    parameters: tuple[str, ...] = ()
    version_filter = ""
    if analysis_version is not None:
        version_filter = "AND analysis_version = ?"
        parameters = (analysis_version,)

    missing = connection.execute(
        f"""
        SELECT DISTINCT
            SUBSTR(created_at, 1, 10) AS stat_date,
            analysis_version
        FROM messages
        WHERE ai_sentiment IS NOT NULL
            AND analysis_version IS NOT NULL
            {version_filter}
            AND NOT EXISTS (
                SELECT 1
                FROM daily_metrics
                WHERE daily_metrics.stat_date = SUBSTR(messages.created_at, 1, 10)
                    AND daily_metrics.analysis_version = messages.analysis_version
            )
        """,
        parameters,
    ).fetchall()
    for stat_date, version in missing:
        _refresh_ai_daily_metrics(
            connection,
            str(stat_date),
            str(version),
            updated_at,
        )


def _clean_error_message(value: str | None) -> str | None:
    """Store a bounded one-line error summary suitable for future UI display."""

    if value is None:
        return None
    cleaned = " ".join(value.split())
    return cleaned[:500] or None


def _escape_like(value: str) -> str:
    """Escape SQLite LIKE wildcards so user search remains literal."""

    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
