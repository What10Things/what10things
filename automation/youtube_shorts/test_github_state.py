"""No-network crash boundaries for the durable GitHub/Buffer transaction."""
import base64
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from buffer_client import AmbiguousSubmission, save_json, set_save_hook
from github_state import BRANCH, GitHubState, RemoteHTTPError, RemoteStateError
from test_buffer_client import FakeClient, INPUT


RECORD = "items/" + "a" * 24 + "/buffer.json"


class FakeGit:
    """Models Git object storage and the actual fast-forward ref constraint."""
    def __init__(self):
        self.objects, self.calls, self.refs = {}, [], {}
        tree = self.put({"tree": [], "truncated": False})
        self.refs["main"] = self.put({"tree": {"sha": tree}, "parents": []})
        self.patch_count = 0
        self.fail_patch_on = None
        self.accept_then_timeout = False
        self.race_next_patch = False
        self.race_branch_creation = False

    def put(self, obj):
        sha = hashlib.sha1(json.dumps(obj, sort_keys=True).encode()).hexdigest()
        self.objects[sha] = {**obj, "sha": sha}
        return sha

    def reference(self, name):
        return {"ref": "refs/heads/" + name, "object": {"type": "commit", "sha": self.refs[name]}}

    def transport(self, method, path, data=None):
        self.calls.append((method, path, data))
        if method == "GET" and path.startswith("/git/ref/heads/"):
            name = path.removeprefix("/git/ref/heads/")
            if name not in self.refs:
                raise RemoteHTTPError(404, method, path)
            return self.reference(name)
        if method == "GET" and path.startswith(("/git/commits/", "/git/trees/", "/git/blobs/")):
            return self.objects[path.rsplit("/", 1)[1]]
        if method == "POST" and path == "/git/trees":
            entries = {entry["path"]: entry for entry in self.objects[data["base_tree"]]["tree"]}
            for entry in data["tree"]:
                content = entry["content"].encode()
                blob = self.put({"encoding": "base64", "content": base64.b64encode(content).decode(), "size": len(content)})
                entries[entry["path"]] = {"path": entry["path"], "mode": entry["mode"], "type": "blob", "sha": blob}
            return self.objects[self.put({"tree": list(entries.values()), "truncated": False})]
        if method == "POST" and path == "/git/commits":
            commit = self.put({**data, "tree": {"sha": data["tree"]}})
            return self.objects[commit]
        if method == "POST" and path == "/git/refs":
            name = data["ref"].removeprefix("refs/heads/")
            if name in self.refs:
                raise RemoteHTTPError(422, method, path)
            self.refs[name] = data["sha"]
            if self.race_branch_creation:
                raise RemoteHTTPError(422, method, path)
            return self.reference(name)
        if method == "PATCH" and path == "/git/refs/heads/" + BRANCH:
            self.patch_count += 1
            assert data["force"] is False
            if self.race_next_patch:
                self.race_next_patch = False
                old = self.refs[BRANCH]
                self.refs[BRANCH] = self.put({"message": "other writer", "tree": self.objects[old]["tree"], "parents": [old]})
            if self.objects[data["sha"]]["parents"] != [self.refs[BRANCH]]:
                raise RemoteHTTPError(422, method, path)
            if self.fail_patch_on == self.patch_count:
                if self.accept_then_timeout:
                    self.refs[BRANCH] = data["sha"]
                raise TimeoutError("Response lost")
            self.refs[BRANCH] = data["sha"]
            return self.reference(BRANCH)
        raise AssertionError((method, path))

    def document(self):
        commit = self.objects[self.refs[BRANCH]]
        tree = self.objects[commit["tree"]["sha"]]
        entry = next(row for row in tree["tree"] if row["path"] == "state.json")
        return json.loads(base64.b64decode(self.objects[entry["sha"]]["content"]))


class DurableBuffer(FakeClient):
    def __init__(self, receipt, remote):
        super().__init__(receipt)
        self.remote = remote

    def _create_short(self, payload):
        # Local write-ahead alone is insufficient on an ephemeral runner.
        assert self.remote.document()["files"][RECORD]["status"] == "confirm_remote"
        return super()._create_short(payload)


class GitHubStateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.addCleanup(set_save_hook, None)
        set_save_hook(None)
        self.base = Path(self.temp.name)
        self.remote = FakeGit()
        self.state = self.make_state("first")
        self.receipt = self.state.root / RECORD
        self.client = DurableBuffer(self.receipt, self.remote)
        set_save_hook(self.state.save_hook)

    def make_state(self, name):
        state = GitHubState(self.base / name, transport=self.remote.transport)
        state.restore()
        return state

    def test_intent_is_remote_before_create_and_new_runner_never_duplicates(self):
        result = self.client.schedule_short(self.receipt, **INPUT)
        second = self.make_state("second")
        set_save_hook(second.save_hook)
        self.client.receipt = second.root / RECORD
        again = self.client.schedule_short(self.client.receipt, **INPUT)
        self.assertEqual(result["post_id"], again["post_id"])
        self.assertEqual(self.client.creates, 1)
        self.assertEqual(self.remote.document()["files"][RECORD]["status"], "queued")

    def test_conflicting_intent_commit_prevents_any_buffer_creation(self):
        self.remote.race_next_patch = True
        with self.assertRaises(RemoteStateError):
            self.client.schedule_short(self.receipt, **INPUT)
        self.assertEqual(self.client.creates, 0)
        self.assertTrue(self.state.poisoned)
        self.assertEqual(json.loads(self.receipt.read_text())["status"], "confirm_remote")
        self.assertNotIn(RECORD, self.remote.document()["files"])
        calls = len(self.remote.calls)
        with self.assertRaises(RemoteStateError):
            save_json(self.state.root / "summary.json", {})
        self.assertEqual(len(self.remote.calls), calls)

    def test_lost_confirmed_receipt_save_reconciles_original_post_on_new_runner(self):
        self.remote.fail_patch_on = 2  # intent succeeds, response receipt does not
        with self.assertRaises(RemoteStateError):
            self.client.schedule_short(self.receipt, **INPUT)
        self.assertEqual(self.client.creates, 1)
        self.assertEqual(self.remote.document()["files"][RECORD]["status"], "confirm_remote")
        second = self.make_state("second")
        set_save_hook(second.save_hook)
        self.client.receipt = second.root / RECORD
        result = self.client.schedule_short(self.client.receipt, **INPUT)
        self.assertEqual(result["post_id"], "yt-post-1")
        self.assertEqual(self.client.creates, 1)

    def test_lost_intent_acknowledgement_fails_closed_before_creation(self):
        self.remote.fail_patch_on, self.remote.accept_then_timeout = 1, True
        with self.assertRaises(RemoteStateError):
            self.client.schedule_short(self.receipt, **INPUT)
        self.assertEqual(self.client.creates, 0)
        self.assertEqual(self.remote.document()["files"][RECORD]["status"], "confirm_remote")
        second = self.make_state("second")
        set_save_hook(second.save_hook)
        self.client.receipt = second.root / RECORD
        with self.assertRaises(AmbiguousSubmission):
            self.client.schedule_short(self.client.receipt, **INPUT)
        self.assertEqual(self.client.creates, 0)

    def test_stale_writer_is_rejected_before_creating_git_objects(self):
        second = self.make_state("second")
        save_json(self.state.root / "catalog.json", {"runs": {"123": True}})
        prior_posts = sum(method == "POST" for method, _, _ in self.remote.calls)
        with self.assertRaises(RemoteStateError):
            second.save_hook(second.root / "summary.json", {"old": True})
        self.assertEqual(sum(method == "POST" for method, _, _ in self.remote.calls), prior_posts)
        self.assertTrue(second.poisoned)

    def test_public_ledger_omits_credentials_and_local_paths(self):
        save_json(self.state.root / "items" / ("a" * 24) / "ready.json", {
            "title": "A public title", "media_url": "https://github.com/a/b/video.mp4",
            "access_token": "private", "nested": {"password": "private", "source_file": "/home/me/episode.mp4"},
            "path_elsewhere": "/tmp/private.mp4", "note": "Could not read /home/me/private/file.mp4",
            "url": "https://example.com/video.mp4?token=private&v=1",
        })
        text = json.dumps(self.remote.document())
        self.assertNotIn("private", text)
        self.assertNotIn("/home/", text)
        self.assertNotIn("/tmp/", text)
        self.assertIn("https://example.com/video.mp4?v=1", text)
        self.assertIn("A public title", text)

    def test_restore_will_not_rollback_conflicting_local_receipt(self):
        save_json(self.receipt, {"status": "confirm_remote"})
        self.receipt.write_text('{"status":"queued","post_id":"newer-local-post"}')
        other = GitHubState(self.state.root, transport=self.remote.transport)
        with self.assertRaises(RemoteStateError):
            other.restore()
        self.assertEqual(json.loads(self.receipt.read_text())["post_id"], "newer-local-post")

    def test_unknown_receipt_path_fails_instead_of_silently_losing_intent(self):
        with self.assertRaises(RemoteStateError):
            save_json(self.state.root / "wrong" / "buffer.json", {"status": "confirm_remote"})
        self.assertTrue(self.state.poisoned)

    def test_extraction_provenance_is_rebuildable_without_remote_write(self):
        before = len(self.remote.calls)
        save_json(self.state.root / "items" / ("a" * 24) / "source.json", {"sha256": "123"})
        self.assertEqual(len(self.remote.calls), before)

    def test_branch_initialization_race_reads_winning_ledger(self):
        remote = FakeGit()
        remote.race_branch_creation = True
        state = GitHubState(self.base / "race", transport=remote.transport)
        result = state.restore()
        self.assertEqual(result["generation"], 0)
        self.assertEqual(remote.document()["files"], {})


if __name__ == "__main__":
    unittest.main()
