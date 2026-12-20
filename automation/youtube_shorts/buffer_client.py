"""Small Buffer client for the What10Things YouTube Shorts publisher.

The API definitions were checked against https://developers.buffer.com/reference.html
on 2026-12-01. Reads may be repeated; a create mutation is never blindly retried.
Keep receipt files outside a disposable checkout and serialize the caller's whole
queue-replenishment job. This module additionally locks each individual receipt.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, time, timedelta, timezone
import fcntl
import json
import os
from pathlib import Path
import tempfile
from typing import Any, Callable, Iterable
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ORGANIZATION_ID = "6b0b52a027eb43eef1e8e28e"
YOUTUBE_CHANNEL_ID = "6b0b5a6c8541f09ecbda7e3a"
YOUTUBE_CHANNEL_URL = "https://www.youtube.com/channel/UCjHkHSi07huYEnSWxRItVaQ"
LONDON = ZoneInfo("Europe/London")
QUEUE_TARGET = 8  # Free plan allows ten; leave space for the daily new episode.
DAILY_CAP = 1
SHORT_GAP = timedelta(hours=24, minutes=15)
QUEUE_STATUSES = {"scheduled", "sending", "needs_approval"}
_SAVE_HOOK: Callable[[Path, Any], None] | None = None

POST_FIELDS = """
id status channelId channelService text dueAt sentAt createdAt externalLink schedulingType
assets { ... on VideoAsset { source thumbnail video { durationMs } } }
metadata { ... on YoutubePostMetadata { title type } }
"""


class BufferError(RuntimeError):
    """An API or response validation failure."""


class SubmissionDeclined(BufferError):
    """Buffer explicitly rejected creation; no post was returned."""


class AmbiguousSubmission(BufferError):
    """A create may have succeeded remotely; automatic replay is unsafe."""


class CapacityUnavailable(BufferError):
    """A queue/day is full or the channel cannot currently publish."""


def parse_datetime(value: str | datetime) -> datetime:
    result = value if isinstance(value, datetime) else datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError("A timezone-aware posting time is required")
    return result


def set_save_hook(hook: Callable[[Path, Any], None] | None):
    """Install a synchronous durability hook; return the previous hook.

    Restore remote state before installing this hook. Hook failures deliberately
    propagate: a pending mutation must not start until its intent is durable.
    """
    global _SAVE_HOOK
    previous, _SAVE_HOOK = _SAVE_HOOK, hook
    return previous


def save_json(path: str | Path, value: Any) -> None:
    """Flush locally, then synchronously confirm configured remote durability."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
        directory_fd = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
    if _SAVE_HOOK is not None:
        _SAVE_HOOK(path, value)


@contextmanager
def receipt_lock(path: str | Path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(path.suffix + ".lock").open("a", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def queued_count(posts: Iterable[dict]) -> int:
    return sum(post.get("status") in QUEUE_STATUSES for post in posts)


def day_count(posts: Iterable[dict], due_at: str | datetime) -> int:
    """Count London allocations separately from the rolling provider window."""
    wanted = parse_datetime(due_at).astimezone(LONDON).date()
    count = 0
    for post in posts:
        status = post.get("status")
        if status not in QUEUE_STATUSES | {"sent"}:
            continue
        stamp = post.get("sentAt") if status == "sent" else post.get("dueAt")
        stamp = stamp or post.get("dueAt")
        if stamp and parse_datetime(stamp).astimezone(LONDON).date() == wanted:
            count += 1
    return count


def rolling_conflict(posts: Iterable[dict], due_at: str | datetime) -> bool:
    """Protect both past sends and later reservations across midnight and DST."""
    due = parse_datetime(due_at).astimezone(timezone.utc)
    for post in posts:
        if post.get("channelId", YOUTUBE_CHANNEL_ID) != YOUTUBE_CHANNEL_ID:
            continue
        status = post.get("status")
        if status not in QUEUE_STATUSES | {"sent"}:
            continue
        stamp = post.get("sentAt" if status == "sent" else "dueAt")
        if not stamp or abs(parse_datetime(stamp).astimezone(timezone.utc) - due) < SHORT_GAP:
            return True
    return False


def choose_slot(
    posts: list[dict], hour: int, minute: int = 0, *, now: datetime | None = None,
    not_before: datetime | None = None, max_per_day: int = DAILY_CAP,
    horizon_days: int = 60,
) -> str:
    """Choose one explicit daily slot without changing Buffer's existing schedule.

    A different caller-selected time can be reserved for the fresh daily Short.
    Exact-slot collisions and days already at capacity are skipped. The API limit
    must still be checked immediately before mutation.
    """
    now = parse_datetime(now or datetime.now(timezone.utc)).astimezone(LONDON)
    lower = max(now + timedelta(minutes=5), parse_datetime(not_before).astimezone(LONDON)) if not_before else now + timedelta(minutes=5)
    clock = time(hour, minute)
    occupied = {
        parse_datetime(p["dueAt"]).astimezone(timezone.utc)
        for p in posts if p.get("status") in QUEUE_STATUSES and p.get("dueAt")
    }
    for offset in range(horizon_days):
        candidate = datetime.combine(lower.date() + timedelta(days=offset), clock, LONDON)
        if candidate < lower or candidate.astimezone(timezone.utc) in occupied:
            continue
        if day_count(posts, candidate) < min(max_per_day, DAILY_CAP) and not rolling_conflict(posts, candidate):
            return candidate.isoformat()
    raise CapacityUnavailable("No free YouTube slot within the scheduling horizon")


def _normal_url(url: str) -> str:
    parts = urlsplit(url)
    return parts.netloc.lower() + parts.path


def _media_urls(post: dict) -> set[str]:
    urls = set()
    for asset in post.get("assets") or []:
        for name in ("source", "url"):
            if asset.get(name):
                urls.add(_normal_url(asset[name]))
        thumbnail = asset.get("thumbnail") or ""
        for value in parse_qs(urlsplit(thumbnail).query).get("url", []):
            urls.add(_normal_url(value))
    return urls


def matching_posts(posts: Iterable[dict], *, media_url: str, title: str, description: str) -> list[dict]:
    """Recognise imported source URLs and Buffer's rewritten media thumbnails.

    Exact title+description is a conservative secondary duplicate guard when
    Buffer has replaced the original source URL after sending a video.
    """
    media = _normal_url(media_url)
    matches = []
    for post in posts:
        if post.get("channelId") != YOUTUBE_CHANNEL_ID:
            continue
        metadata = post.get("metadata") or {}
        exact_copy = metadata.get("title") == title and post.get("text") == description
        if media in _media_urls(post) or exact_copy:
            matches.append(post)
    return matches


class BufferClient:
    def __init__(self, token: str | None = None, *, transport: Callable | None = None):
        self.token = token if token is not None else os.environ.get("BUFFER_ACCESS_TOKEN", "")
        if not self.token and transport is None:
            raise BufferError("BUFFER_ACCESS_TOKEN is not configured")
        self.transport = transport

    def _request(self, query: str, variables: dict) -> dict:
        if self.transport is not None:
            payload = self.transport(query, variables)
        else:
            request = Request(
                "https://api.buffer.com",
                data=json.dumps({"query": query, "variables": variables}).encode(),
                headers={"Content-Type": "application/json", "Authorization": "Bearer " + self.token},
            )
            # Do not retry here: this helper serves both reads and createPost.
            with urlopen(request, timeout=45) as response:
                payload = json.load(response)
        if not isinstance(payload, dict):
            raise BufferError("Buffer returned an invalid response")
        if payload.get("errors"):
            errors = "; ".join(str(e.get("message", "GraphQL error")) for e in payload["errors"])
            raise BufferError("Buffer GraphQL: " + errors[:800])
        if not isinstance(payload.get("data"), dict):
            raise BufferError("Buffer response has no data")
        data = payload["data"]
        # The Brain adapter queries this endpoint directly. Apply the local
        # veto to capacity reads only, retaining the provider value for audit.
        inputs = variables.get("input") or {}
        if ("dailyPostingLimits" in data and inputs.get("channelIds") == [YOUTUBE_CHANNEL_ID]
                and inputs.get("date") and data["dailyPostingLimits"]):
            if rolling_conflict(self.posts(YOUTUBE_CHANNEL_ID), inputs["date"]):
                rows = [dict(row, providerIsAtLimit=row.get("isAtLimit"),
                             rollingConflict=True, isAtLimit=True)
                        if row.get("channelId") == YOUTUBE_CHANNEL_ID else row
                        for row in data["dailyPostingLimits"]]
                return dict(data, dailyPostingLimits=rows)
        return data

    def channel(self) -> dict:
        query = """query($input:ChannelInput!){channel(input:$input){
          id name service organizationId externalLink isDisconnected isLocked isQueuePaused timezone
        }}"""
        channel = self._request(query, {"input": {"id": YOUTUBE_CHANNEL_ID}}).get("channel")
        if not channel or channel.get("id") != YOUTUBE_CHANNEL_ID or channel.get("service") != "youtube" or channel.get("organizationId") != ORGANIZATION_ID:
            raise BufferError("The verified What10Things YouTube channel was not returned")
        # Wrong channel reconnects must be detected even if the Buffer ID is reused.
        if channel.get("externalLink") and _normal_url(channel["externalLink"]) != _normal_url(YOUTUBE_CHANNEL_URL):
            raise BufferError("YouTube channel identity changed; reconciliation required")
        if channel.get("timezone") != "Europe/London":
            raise BufferError("The YouTube channel timezone changed; revise the scheduling plan")
        return channel

    def posts(self, channel_id: str = YOUTUBE_CHANNEL_ID, statuses: list[str] | None = None) -> list[dict]:
        query = "query($input:PostsInput!,$after:String){posts(first:100,after:$after,input:$input){edges{node{" + POST_FIELDS + "}}pageInfo{endCursor hasNextPage}}}"
        filters: dict[str, Any] = {"channelIds": [channel_id]}
        if statuses is not None:
            filters["status"] = statuses
        inputs = {"organizationId": ORGANIZATION_ID, "filter": filters,
                  "sort": [{"field": "createdAt", "direction": "desc"}]}
        posts, cursor, seen = [], None, set()
        for _ in range(100):
            data = self._request(query, {"input": inputs, "after": cursor}).get("posts")
            if not isinstance(data, dict) or "pageInfo" not in data or "edges" not in data:
                raise BufferError("Buffer's post list was incomplete")
            posts.extend(edge["node"] for edge in data["edges"] or [])
            if not data["pageInfo"].get("hasNextPage"):
                return posts
            cursor = data["pageInfo"].get("endCursor")
            if not cursor or cursor in seen:
                raise BufferError("Buffer pagination repeated or omitted a cursor")
            seen.add(cursor)
        raise BufferError("Buffer history exceeded the bounded pagination limit")

    def post(self, post_id: str) -> dict:
        query = "query($input:PostInput!){post(input:$input){" + POST_FIELDS + "}}"
        post = self._request(query, {"input": {"id": post_id}}).get("post")
        if not post or post.get("id") != post_id or post.get("channelId") != YOUTUBE_CHANNEL_ID:
            raise BufferError("A recorded YouTube post could not be reconciled")
        return post

    def daily_limit(self, due_at: str) -> dict:
        query = """query($input:DailyPostingLimitsInput!){dailyPostingLimits(input:$input){
          channelId isAtLimit limit scheduled sent
        }}"""
        values = self._request(query, {"input": {"channelIds": [YOUTUBE_CHANNEL_ID], "date": due_at}}).get("dailyPostingLimits")
        result = next((row for row in values or [] if row.get("channelId") == YOUTUBE_CHANNEL_ID), None)
        if result is None:
            raise BufferError("YouTube daily capacity could not be verified")
        return result

    def _create_short(self, payload: dict) -> dict:
        # Return only confirmation fields. Media/transcoding fields may not yet
        # be ready, and a field-resolution error must not hide a successful write.
        query = """mutation($input:CreatePostInput!){createPost(input:$input){
          __typename ... on PostActionSuccess{post{
            id status channelId dueAt sentAt externalLink schedulingType
          }} ... on MutationError{message}
        }}"""
        result = self._request(query, {"input": payload}).get("createPost") or {}
        post = result.get("post")
        if post and post.get("id"):
            if post.get("channelId") != YOUTUBE_CHANNEL_ID:
                raise AmbiguousSubmission("Buffer returned an unexpected destination")
            return post
        if result.get("message") and result.get("__typename") in {
            "InvalidInputError", "NotFoundError", "UnauthorizedError", "LimitReachedError",
            "PostInvalidInputError", "PostLimitReachedError", "PostChannelNotFoundError",
        }:
            raise SubmissionDeclined(str(result["message"])[:800])
        # An internal/proxy failure does not prove that the write was rejected.
        # Preserve the intent for reconciliation instead of retrying the mutation.
        raise AmbiguousSubmission("Buffer did not confirm whether it accepted the Short")

    @staticmethod
    def _record_post(receipt: dict, post: dict) -> dict:
        receipt = dict(receipt)
        remote = post["status"]
        receipt.update(post_id=post["id"], remote_status=remote, due_at=post.get("dueAt"),
                       external_link=post.get("externalLink"), sent_at=post.get("sentAt"),
                       checked_at=datetime.now(timezone.utc).isoformat(),
                       status={"sent": "sent", "error": "delivery_failed", "draft": "draft",
                               "needs_approval": "needs_approval"}.get(remote, "queued"))
        return receipt

    def refresh_receipt(self, receipt_path: str | Path) -> dict:
        path = Path(receipt_path)
        with receipt_lock(path):
            record = json.loads(path.read_text())
            if not record.get("post_id"):
                raise AmbiguousSubmission("This receipt has no confirmed Buffer post ID")
            record = self._record_post(record, self.post(record["post_id"]))
            save_json(path, record)
            return record

    def schedule_short(
        self, receipt_path: str | Path, *, source_key: str, media_url: str,
        title: str, description: str, due_at: str, duration_seconds: float,
        width: int, height: int, queue_target: int = QUEUE_TARGET,
    ) -> dict:
        """Create at most one automatic Short for this durable receipt.

        Parent may seed {source_key, channel_id, post_id, status} for submissions
        already created through the connector. Existing receipts always refresh
        the recorded post; editing the source never silently creates a duplicate.
        A timed-out mutation remains confirm_remote until a unique post is found.
        """
        if not source_key or not title.strip() or len(title) > 100:
            raise ValueError("A stable source key and a title of 1–100 characters are required")
        if len(description) > 5000 or not 0 < duration_seconds <= 180:
            raise ValueError("Short must fit YouTube's description and three-minute limits")
        if not 1 <= queue_target <= 10:
            raise ValueError("Queue target must stay within the free plan's ten-post capacity")
        if not 0 < width <= height or height <= 0:
            raise ValueError("Short must be square or portrait")
        if urlsplit(media_url).scheme != "https":
            raise ValueError("The hosted video needs an HTTPS URL")
        due = parse_datetime(due_at)
        path = Path(receipt_path)
        with receipt_lock(path):
            record = json.loads(path.read_text()) if path.exists() else None
            if record:
                if record.get("source_key") not in (None, source_key):
                    raise BufferError("Receipt belongs to a different source")
                if record.get("channel_id", record.get("channel", YOUTUBE_CHANNEL_ID)) != YOUTUBE_CHANNEL_ID:
                    raise BufferError("Receipt belongs to a different channel")
                if record.get("post_id"):
                    record = self._record_post(record, self.post(record["post_id"]))
                    save_json(path, record)
                    return record

            channel = self.channel()
            if any(channel.get(field) for field in ("isDisconnected", "isLocked", "isQueuePaused")):
                raise CapacityUnavailable("YouTube cannot publish until its Buffer connection/queue is available")
            posts = self.posts()
            # Prefer the originally attempted content while resolving uncertainty.
            prior = record if record and record.get("status") == "confirm_remote" else None
            candidates = matching_posts(
                posts, media_url=prior.get("media_url", media_url) if prior else media_url,
                title=prior.get("title", title) if prior else title,
                description=prior.get("description", description) if prior else description,
            )
            if len(candidates) > 1:
                raise AmbiguousSubmission("Several matching YouTube posts exist; no duplicate will be created")
            if candidates:
                record = self._record_post(record or {"source_key": source_key, "channel_id": YOUTUBE_CHANNEL_ID,
                                                     "media_url": media_url, "title": title, "description": description}, candidates[0])
                save_json(path, record)
                return record
            if prior:
                raise AmbiguousSubmission("A previous YouTube submission has no confirmed result; do not replay it")
            if due <= datetime.now(timezone.utc):
                raise ValueError("Choose a future slot for automatic scheduling")
            if queued_count(posts) >= queue_target:
                raise CapacityUnavailable("YouTube queue has reached the configured buffer target")
            if rolling_conflict(posts, due) or day_count(posts, due) >= DAILY_CAP:
                raise CapacityUnavailable("YouTube slot conflicts with a send or reservation")
            limits = self.daily_limit(due_at)
            if (limits.get("isAtLimit") is not False
                    or any(type(limits.get(k)) is not int or limits[k] < 0 for k in ("scheduled", "sent", "limit"))
                    or limits["scheduled"] + limits["sent"] >= min(DAILY_CAP, limits["limit"])):
                raise CapacityUnavailable(
                    f"Buffer reports no YouTube publishing capacity for {due_at}. "
                    f"Limit {limits.get('limit')}, scheduled {limits.get('scheduled')}, "
                    f"sent {limits.get('sent')}, at limit {limits.get('isAtLimit')}"
                )
            record = {
                "version": 1, "source_key": source_key, "channel_id": YOUTUBE_CHANNEL_ID,
                "media_url": media_url, "title": title, "description": description,
                "due_at": due_at, "status": "confirm_remote",
                "attempted_at": datetime.now(timezone.utc).isoformat(),
            }
            payload = {
                "channelId": YOUTUBE_CHANNEL_ID, "text": description, "schedulingType": "automatic",
                "mode": "customScheduled", "dueAt": due_at, "saveToDraft": False,
                "assets": [{"video": {"url": media_url}}],
                "metadata": {"youtube": {
                    "type": "short", "title": title, "categoryId": "27", "privacy": "public",
                    "madeForKids": False, "isAiGenerated": True, "license": "youtube", "embeddable": True,
                }},
            }
            # The intent reaches durable storage before the remote side effect.
            save_json(path, record)
            try:
                post = self._create_short(payload)
            except SubmissionDeclined as exc:
                record.update(status="declined", error=str(exc))
                save_json(path, record)
                raise
            except Exception as exc:
                # Includes transport timeout and GraphQL partial responses. Keep
                # the intent. A later call will reconcile; it will not create again.
                raise AmbiguousSubmission("YouTube submission requires reconciliation before retry") from exc
            record = self._record_post(record, post)
            save_json(path, record)
            if post.get("schedulingType") not in (None, "automatic"):
                raise BufferError("Buffer created a reminder; inspect the existing post instead of recreating it")
            if post.get("status") not in {"scheduled", "sending", "sent"}:
                raise BufferError("Buffer did not schedule automatic publication; inspect the recorded post")
            return record
