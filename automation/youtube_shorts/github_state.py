"""Durable public publishing receipts on a dedicated GitHub branch.

Usage, before any Buffer work::

    store = GitHubState(state_dir)
    store.restore()  # fresh local state directory; abort on any failure
    set_save_hook(store.save_hook)

Every save is synchronous. The new Git commit has exactly the observed head as
its parent, and the ref update explicitly forbids force, so a concurrent writer
cannot overwrite newer receipts. Any failed/uncertain update poisons this store:
the caller must stop the run, then restore a new instance on a fresh runner.
The Buffer write-ahead intent consequently reaches GitHub before createPost.

GitHub Git Database API, checked 2026-12-01:
https://docs.github.com/en/rest/git/refs#update-a-reference
https://docs.github.com/en/rest/git/trees#create-a-tree
https://docs.github.com/en/rest/git/commits#create-a-commit
"""
from __future__ import annotations

import base64
from datetime import datetime, timezone
import json
import os
from pathlib import Path, PurePosixPath
import re
import tempfile
from typing import Any, Callable
from urllib.error import HTTPError
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

REPOSITORY = "What10Things/what10things"
BRANCH = "youtube-shorts-state"
MAX_BYTES = 16 * 1024 * 1024
_RECORD = re.compile(r"(?:items|records)/[0-9a-f]{24}/(?:buffer|ready|host|cover|episode\.edit)\.json\Z")
_SECRET_KEY = re.compile(r"(?:token|secret|password|authorization|credential|cookie|api[_-]?key)", re.I)
_LOCAL_KEYS = {"source_file", "output_file", "source_path", "output_path", "local_path", "state_dir", "cache_dir"}
_DROP = object()


class RemoteStateError(RuntimeError):
    """Publishing must stop because durable receipt storage is not confirmed."""


class RemoteHTTPError(RemoteStateError):
    def __init__(self, status: int, method: str, path: str):
        self.status = status
        super().__init__(f"GitHub state API {method} {path} returned HTTP {status}")


def _allowed(path: str) -> bool:
    return path in {"catalog.json", "summary.json"} or _RECORD.fullmatch(path) is not None


def _public(value: Any, secrets: tuple[str, ...]) -> Any:
    """Only public publishing metadata belongs in this public branch."""
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise RemoteStateError("Receipt JSON contains a non-string key")
            if _SECRET_KEY.search(key) or key.lower() in _LOCAL_KEYS:
                continue
            clean = _public(item, secrets)
            if clean is not _DROP:
                result[key] = clean
        return result
    if isinstance(value, list):
        return [clean for item in value if (clean := _public(item, secrets)) is not _DROP]
    if isinstance(value, str):
        if value.startswith(("/", "~/", "file://")) or re.match(r"^[A-Za-z]:[\\/]", value):
            return _DROP
        for secret in secrets:
            value = value.replace(secret, "[redacted]")
        value = re.sub(r"(?:/home/|/workspace/|/tmp/|/runner/)[^\s\"'<>]+", "[local path]", value)
        if value.startswith(("https://", "http://")):
            parsed = urlsplit(value)
            if parsed.username or parsed.password:
                return _DROP
            query = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True)
                     if not _SECRET_KEY.search(k) and not re.search(r"^(?:sig|signature|x-amz-|x-goog-)", k, re.I)]
            value = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(query), parsed.fragment))
        return value
    if value is None or isinstance(value, (bool, int, float)):
        return value
    raise RemoteStateError("Receipt contains a value that is not JSON data")


def _atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
        directory = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(name):
            os.unlink(name)


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise RemoteStateError("GitHub state API unexpectedly redirected; publishing stopped")


class GitHubState:
    def __init__(self, state_dir: str | Path, *, token: str | None = None,
                 transport: Callable | None = None):
        self.root = Path(state_dir).resolve()
        self.token = token if token is not None else os.environ.get("GH_MEDIA_TOKEN", os.environ.get("GITHUB_TOKEN", ""))
        if not self.token and transport is None:
            raise RemoteStateError("GH_MEDIA_TOKEN is required for durable publishing receipts")
        if os.environ.get("GITHUB_REPOSITORY", REPOSITORY).lower() != REPOSITORY.lower():
            raise RemoteStateError("Durable publishing state belongs to the What10Things repository")
        self.transport = transport
        self.writer = uuid4().hex
        self.head = self.tree = None
        self.document = None
        self.poisoned = False
        self.secrets = tuple(value for value in (self.token, os.environ.get("BUFFER_ACCESS_TOKEN", "")) if len(value) >= 8)

    def _request(self, method: str, path: str, data: dict | None = None) -> dict:
        if self.transport is not None:
            result = self.transport(method, path, data)
        else:
            request = Request("https://api.github.com/repos/" + REPOSITORY + path,
                              method=method,
                              data=json.dumps(data).encode() if data is not None else None,
                              headers={"Authorization": "Bearer " + self.token,
                                       "Accept": "application/vnd.github+json",
                                       "Content-Type": "application/json",
                                       "X-GitHub-Api-Version": "2022-11-28"})
            try:
                with build_opener(_NoRedirect()).open(request, timeout=45) as response:
                    result = json.load(response)
            except HTTPError as exc:
                raise RemoteHTTPError(exc.code, method, path) from None
        if not isinstance(result, dict):
            raise RemoteStateError("GitHub returned incomplete publishing state")
        return result

    def _head(self, branch: str = BRANCH) -> str:
        result = self._request("GET", "/git/ref/heads/" + branch)
        if result.get("ref") != "refs/heads/" + branch or result.get("object", {}).get("type") != "commit":
            raise RemoteStateError("GitHub returned a different state reference")
        return self._sha(result["object"])

    @staticmethod
    def _sha(result: dict) -> str:
        sha = result.get("sha", "")
        if not isinstance(sha, str) or re.fullmatch(r"[0-9a-f]{40}", sha) is None:
            raise RemoteStateError("GitHub state response omitted a valid object SHA")
        return sha

    def _commit(self, document: dict, head: str, tree: str) -> tuple[str, str]:
        content = json.dumps(document, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
        if len(content.encode()) > MAX_BYTES:
            raise RemoteStateError("Publishing ledger exceeds its bounded size")
        tree = self._sha(self._request("POST", "/git/trees", {
            "base_tree": tree,
            "tree": [{"path": "state.json", "mode": "100644", "type": "blob", "content": content}],
        }))
        commit = self._sha(self._request("POST", "/git/commits", {
            "message": f"Record YouTube publishing state {document['generation']} [skip ci]",
            "tree": tree, "parents": [head],
        }))
        return commit, tree

    def _initial_head(self) -> str:
        try:
            return self._head()
        except RemoteHTTPError as exc:
            if exc.status != 404:
                raise
        main = self._head("main")
        tree = self._sha(self._request("GET", "/git/commits/" + main)["tree"])
        document = {"schema_version": 1, "repository": REPOSITORY, "branch": BRANCH,
                    "generation": 0, "files": {}}
        # Create the ledger before exposing the branch, so a crash never leaves
        # an existing branch with missing/ambiguous initial state.
        commit, _ = self._commit(document, main, tree)
        try:
            result = self._request("POST", "/git/refs", {"ref": "refs/heads/" + BRANCH, "sha": commit})
            if result.get("object", {}).get("sha") != commit:
                raise RemoteStateError("GitHub did not confirm creation of the state branch")
        except RemoteHTTPError as exc:
            if exc.status not in {409, 422}:
                raise
            # A parallel initializer may have won. Re-read without overwriting it.
        return self._head()

    def restore(self) -> dict:
        """Restore into a fresh state directory before installing the save hook.

        Existing, different local receipts are never rolled back or discarded.
        A failed store cannot be reused even by calling restore again.
        """
        if self.poisoned or self.document is not None:
            raise RemoteStateError("Use a new state store and fresh directory for recovery")
        try:
            head = self._initial_head()
            tree = self._sha(self._request("GET", "/git/commits/" + head)["tree"])
            entries = self._request("GET", "/git/trees/" + tree)
            if entries.get("truncated") or not isinstance(entries.get("tree"), list):
                raise RemoteStateError("GitHub state tree was incomplete")
            matches = [entry for entry in entries["tree"] if entry.get("path") == "state.json"]
            if len(matches) != 1 or matches[0].get("type") != "blob" or matches[0].get("mode") != "100644":
                raise RemoteStateError("Existing state branch has no valid ledger; do not recreate it")
            blob = self._request("GET", "/git/blobs/" + self._sha(matches[0]))
            if blob.get("encoding") != "base64" or blob.get("size", MAX_BYTES + 1) > MAX_BYTES:
                raise RemoteStateError("GitHub state blob is invalid or too large")
            content = base64.b64decode(blob["content"], validate=False)
            if len(content) > MAX_BYTES:
                raise RemoteStateError("GitHub state blob exceeds its bounded size")
            document = json.loads(content)
            if (not isinstance(document, dict) or document.get("schema_version") != 1
                    or document.get("repository") != REPOSITORY or document.get("branch") != BRANCH
                    or type(document.get("generation")) is not int or document["generation"] < 0
                    or not isinstance(document.get("files"), dict)):
                raise RemoteStateError("GitHub publishing ledger schema is invalid")
            files = document["files"]
            for name, value in files.items():
                if not isinstance(name, str) or not _allowed(name) or not isinstance(value, dict):
                    raise RemoteStateError("GitHub ledger contains an unexpected state path or record")
                target = self.root / PurePosixPath(name)
                if not target.resolve().is_relative_to(self.root):
                    raise RemoteStateError("Local publishing state contains an unsafe link")
            # Never replace a newer local write after an interrupted remote save.
            for target in self.root.rglob("*.json") if self.root.exists() else ():
                name = target.relative_to(self.root).as_posix()
                if _allowed(name) and (name not in files or _public(json.loads(target.read_text()), self.secrets) != files[name]):
                    raise RemoteStateError("Local and remote publishing state differ; use a fresh directory")
            if self._head() != head:
                raise RemoteStateError("State changed while restoring; start a fresh run")
            for name, value in files.items():
                _atomic_json(self.root / name, _public(value, self.secrets))
            self.head, self.tree, self.document = head, tree, document
            return {"head": head, "generation": document["generation"], "files": len(files)}
        except Exception as exc:
            self.poisoned = True
            if isinstance(exc, RemoteStateError):
                raise
            raise RemoteStateError("Could not confirm durable publishing state; publishing stopped") from exc

    def save_hook(self, path: Path, value: Any) -> None:
        """Called by buffer_client.save_json after local fsync, before it returns."""
        if self.poisoned or self.document is None:
            raise RemoteStateError("Remote state is unavailable; no further publishing is allowed")
        try:
            target = Path(path).resolve()
            if not target.is_relative_to(self.root):
                raise RemoteStateError("Publishing receipt is outside its durable state directory")
            name = target.relative_to(self.root).as_posix()
            if not _allowed(name):
                if target.name in {"buffer.json", "ready.json", "host.json", "cover.json"}:
                    raise RemoteStateError("Publishing receipt uses an unsupported durable state path")
                return  # media extraction provenance and other rebuildable cache files
            clean = _public(value, self.secrets)
            if not isinstance(clean, dict):
                raise RemoteStateError("Publishing state records must be JSON objects")
            if self._head() != self.head:
                raise RemoteStateError("Publishing ledger changed; stale writer stopped")
            if self.document["files"].get(name) == clean:
                return
            document = {**self.document, "generation": self.document["generation"] + 1,
                        "updated_at": datetime.now(timezone.utc).isoformat(), "writer_id": self.writer,
                        "files": {**self.document["files"], name: clean}}
            commit, tree = self._commit(document, self.head, self.tree)
            result = self._request("PATCH", "/git/refs/heads/" + BRANCH, {"sha": commit, "force": False})
            if result.get("object", {}).get("sha") != commit:
                raise RemoteStateError("GitHub did not confirm the durable state update")
            self.head, self.tree, self.document = commit, tree, document
        except Exception as exc:
            self.poisoned = True
            if isinstance(exc, RemoteStateError):
                raise
            raise RemoteStateError("Remote receipt persistence is uncertain; stop and reconcile on a fresh run") from exc
