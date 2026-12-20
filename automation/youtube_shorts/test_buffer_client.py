"""No-network checks for duplicate prevention and bounded queue scheduling."""
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import quote

from buffer_client import (
    AmbiguousSubmission, BufferClient, BufferError, CapacityUnavailable,
    ORGANIZATION_ID, YOUTUBE_CHANNEL_ID, YOUTUBE_CHANNEL_URL, SubmissionDeclined,
    choose_slot, day_count, rolling_conflict, matching_posts, save_json,
)


SOURCE = "https://github.com/What10Things/what10things/releases/download/media/book-123.mp4"
INPUT = dict(source_key="book-123", media_url=SOURCE, title="Why does the Moon turn?",
             description="A complete explanation. #Shorts #What10Things",
             due_at="2030-12-01T18:00:00+00:00", duration_seconds=175, width=1080, height=1920)


class FakeClient(BufferClient):
    def __init__(self, receipt):
        super().__init__(transport=lambda *_: None)
        self.receipt, self.rows, self.creates = receipt, [], 0
        self.timeout, self.at_limit = False, False

    def channel(self):
        return {"id": YOUTUBE_CHANNEL_ID, "isDisconnected": False, "isLocked": False, "isQueuePaused": False}

    def posts(self, *args, **kwargs):
        return list(self.rows)

    def post(self, post_id):
        return next(p for p in self.rows if p["id"] == post_id)

    def daily_limit(self, due_at):
        return {"channelId": YOUTUBE_CHANNEL_ID, "isAtLimit": self.at_limit, "limit": 2, "scheduled": 0, "sent": 0}

    def _create_short(self, payload):
        self.creates += 1
        # A crash/timeout can only happen after the mutation intent is on disk.
        assert json.loads(self.receipt.read_text())["status"] == "confirm_remote"
        self.last_payload = payload
        if self.timeout:
            raise TimeoutError("Response lost after acceptance")
        row = {"id": "yt-post-1", "status": "scheduled", "channelId": YOUTUBE_CHANNEL_ID,
               "dueAt": payload["dueAt"], "text": payload["text"], "schedulingType": "automatic",
               "metadata": payload["metadata"]["youtube"], "assets": [{"source": SOURCE}]}
        self.rows.append(row)
        return row


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.receipt = Path(self.temp.name) / "book.json"
        self.client = FakeClient(self.receipt)

    def test_no_intent_or_create_inside_rolling_window(self):
        self.client.rows = [{"status": "sent", "sentAt": "2030-11-30T20:13:16Z"}]
        with self.assertRaises(CapacityUnavailable):
            self.client.schedule_short(self.receipt, **INPUT)
        self.assertEqual(self.client.creates, 0)
        self.assertFalse(self.receipt.exists())

    def test_brain_capacity_read_preserves_provider_evidence(self):
        row = dict(channelId=YOUTUBE_CHANNEL_ID, isAtLimit=False, limit=1, scheduled=0, sent=0)
        self.client.transport = lambda *_: {"data": {"dailyPostingLimits": [row]}}
        self.client.rows = [{"status": "sent", "sentAt": "2026-12-19T20:13:16Z"}]
        blocked = BufferClient.daily_limit(self.client, "2026-12-20T00:01:00Z")
        self.assertTrue(blocked["isAtLimit"])
        self.assertFalse(blocked["providerIsAtLimit"])
        self.assertEqual(BufferClient.daily_limit(self.client, "2026-12-20T20:30:00Z"), row)

    def test_future_booking_and_spring_clock_change(self):
        future = [{"status": "scheduled", "dueAt": "2026-03-29T19:00:00+01:00"}]
        self.assertTrue(rolling_conflict(future, "2026-03-28T19:00:00Z"))
        self.assertFalse(rolling_conflict(future, "2026-03-28T17:45:00Z"))
        self.assertTrue(rolling_conflict([{"status": "sending"}], INPUT["due_at"]))
        self.assertFalse(rolling_conflict([{"status": "sending", "channelId": "tiktok"}], INPUT["due_at"]))

    def test_repeated_job_never_creates_a_second_post(self):
        first = self.client.schedule_short(self.receipt, **INPUT)
        second = self.client.schedule_short(self.receipt, **INPUT)
        self.assertEqual(first["post_id"], second["post_id"])
        self.assertEqual(self.client.creates, 1)
        self.assertEqual(self.client.last_payload["metadata"]["youtube"]["type"], "short")

    def test_timeout_is_not_replayed_when_remote_result_is_missing(self):
        self.client.timeout = True
        with self.assertRaises(AmbiguousSubmission):
            self.client.schedule_short(self.receipt, **INPUT)
        with self.assertRaises(AmbiguousSubmission):
            self.client.schedule_short(self.receipt, **INPUT)
        self.assertEqual(self.client.creates, 1)
        self.assertEqual(json.loads(self.receipt.read_text())["status"], "confirm_remote")

    def test_timeout_reconciles_buffer_rewritten_source_via_thumbnail(self):
        self.client.timeout = True
        with self.assertRaises(AmbiguousSubmission):
            self.client.schedule_short(self.receipt, **INPUT)
        self.client.rows.append({"id": "already-sent", "status": "sent", "channelId": YOUTUBE_CHANNEL_ID,
                                "assets": [{"source": "https://buffer.example/changed.mp4",
                                            "thumbnail": "https://images.buffer.com/thumb?url=" + quote(SOURCE, safe="")}],
                                "text": "different", "metadata": {"title": "different"}})
        record = self.client.schedule_short(self.receipt, **INPUT)
        self.assertEqual(record["post_id"], "already-sent")
        self.assertEqual(record["status"], "sent")
        self.assertEqual(self.client.creates, 1)

    def test_queue_and_day_caps_prevent_mutation(self):
        self.client.rows = [{"id": str(i), "status": "scheduled", "channelId": YOUTUBE_CHANNEL_ID,
                             "dueAt": "2030-12-03T18:00:00+00:00"} for i in range(8)]
        with self.assertRaises(CapacityUnavailable):
            self.client.schedule_short(self.receipt, **INPUT)
        self.client.rows.clear()
        self.client.at_limit = True
        with self.assertRaisesRegex(CapacityUnavailable, "Limit 2, scheduled 0, sent 0, at limit True"):
            self.client.schedule_short(self.receipt, **INPUT)
        self.assertEqual(self.client.creates, 0)
        self.assertFalse(self.receipt.exists())

    def test_connector_seed_receipt_is_refreshed_without_creation(self):
        self.client.rows = [{"id": "seeded", "status": "scheduled", "channelId": YOUTUBE_CHANNEL_ID}]
        save_json(self.receipt, {"source_key": INPUT["source_key"], "post_id": "seeded", "channel_id": YOUTUBE_CHANNEL_ID})
        result = self.client.schedule_short(self.receipt, **INPUT)
        self.assertEqual(result["post_id"], "seeded")
        self.assertEqual(self.client.creates, 0)

    def test_overlength_video_is_rejected_before_any_creation(self):
        with self.assertRaises(ValueError):
            self.client.schedule_short(self.receipt, **{**INPUT, "duration_seconds": 266.3})
        self.assertEqual(self.client.creates, 0)


class PaginationAndSchedulingTests(unittest.TestCase):
    def test_internal_and_proxy_errors_do_not_allow_blind_retry(self):
        for name in ("UnexpectedError", "RestProxyError"):
            client = BufferClient(transport=lambda *_: {"data": {"createPost": {"__typename": name, "message": "failure"}}})
            with self.assertRaises(AmbiguousSubmission):
                client._create_short({})

    def test_known_validation_rejection_can_be_distinguished(self):
        client = BufferClient(transport=lambda *_: {"data": {"createPost": {"__typename": "InvalidInputError", "message": "Invalid duration"}}})
        with self.assertRaises(SubmissionDeclined):
            client._create_short({})

    def test_pagination_uses_cursor_and_combines_both_pages(self):
        cursors = []
        def transport(query, variables):
            cursors.append(variables["after"])
            last = variables["after"] == "page-2"
            return {"data": {"posts": {"edges": [{"node": {"id": "second" if last else "first"}}],
                                      "pageInfo": {"endCursor": "end" if last else "page-2", "hasNextPage": not last}}}}
        posts = BufferClient(transport=transport).posts()
        self.assertEqual(cursors, [None, "page-2"])
        self.assertEqual([p["id"] for p in posts], ["first", "second"])

    def test_london_day_accounting_handles_british_summer_time(self):
        posts = [{"status": "sent", "sentAt": "2030-06-01T23:30:00Z"}]
        self.assertEqual(day_count(posts, "2030-06-02T12:00:00+01:00"), 1)
        self.assertEqual(day_count(posts, "2030-06-01T12:00:00+01:00"), 0)

    def test_slot_skips_a_full_day_and_returns_london_offset(self):
        posts = [{"status": "scheduled", "dueAt": f"2030-06-01T{hour}:00:00+01:00"} for hour in ("12", "18")]
        slot = choose_slot(posts, 19, now=datetime(2030, 6, 1, 9, tzinfo=timezone.utc))
        self.assertEqual(slot, "2030-06-02T19:00:00+01:00")

    def test_duplicate_matching_does_not_use_another_channel(self):
        rows = [{"channelId": "tiktok", "assets": [{"source": SOURCE}]}]
        self.assertEqual(matching_posts(rows, media_url=SOURCE, title="x", description="x"), [])


if __name__ == "__main__":
    unittest.main()
