"""Helpers shared by the tests, which they import directly.

Fixtures live in conftest.py; the repository root has a conftest.py of its
own, so importing from "conftest" would be ambiguous.
"""

import json
from pathlib import Path
from unittest.mock import MagicMock

from picard.album_requests import TaskType
from picard.plugin3.manager.install import get_plugin_directory_name
from picard.plugin3.manifest import PluginManifest
from picard.plugin3.plugin import Plugin
from picard.webservice import WSRequest
from PyQt6 import QtCore, QtNetwork

from hierarchy import WorkInfo, apply_tags, resolve

#: The repository, which is the plugin.
ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).parent / "fixtures"
WORKS = FIXTURES / "works"
TITLES = FIXTURES / "titles"
PARTS = FIXTURES / "part_names"


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


def recording(release: str, disc: int, number: int) -> dict:
    """The recording of a fixture release's track, a fresh copy each call."""
    medium = load_fixture(release)["media"][disc - 1]
    return medium["tracks"][number - 1]["recording"]


def load_work(work_id: str) -> dict:
    return json.loads((WORKS / f"{work_id}.json").read_text(encoding="utf-8"))


CANCELLED = QtNetwork.QNetworkReply.NetworkError.OperationCanceledError


def request_url(path: str, **kwargs) -> QtCore.QUrl:
    """The URL Picard requests for a path on MusicBrainz, query and all."""
    url = QtCore.QUrl(f"https://musicbrainz.org/ws/2{path}")
    return WSRequest(method="GET", url=url, handler=print, **kwargs).url()


def finished_reply(url: QtCore.QUrl | str, error=CANCELLED) -> MagicMock:
    """A reply to a request for ``url``, or for a path on MusicBrainz, as Picard's network
    manager reports it finished."""
    if isinstance(url, str):
        url = QtCore.QUrl(f"https://musicbrainz.org{url}")
    reply = MagicMock()
    reply.error.return_value = error
    reply.request.return_value.url.return_value = url
    return reply


#: Every fixture work, as its lookup gives it.
ALL_WORKS = {path.stem: WorkInfo.from_json(load_work(path.stem)) for path in WORKS.glob("*.json")}


def tag(metadata, in_track, works, title=None, convert=None):
    """Tag a track of the given performances as the plugin does, returning its segments."""
    segments = resolve(in_track, works).segments
    apply_tags(metadata, segments, title, performed=in_track, convert=convert)
    return segments


def change_from_now(title: str, got, result: str, now: dict) -> str | None:
    """How a real title's result has changed from what ``now`` records, if it has.

    ``now`` has the titles read wrongly today, with what they give, and
    ``result`` is "right" or how the title is read wrongly.
    """
    if title not in now:
        return None if result == "right" else f"Broken, {result}: {title!r} gives {got!r}"
    if result == "right":
        return f"Fixed, remove from NOW: {title!r} gives {got!r}"
    if got != now[title]:
        return f"Still {result}, update NOW: {title!r} gives {got!r}"
    return None


def without_credits(recording: dict, credits=("composer",)) -> dict:
    """A recording with the given credits removed from the works it performs."""
    for rel in recording["relations"]:
        if rel.get("type") == "performance":
            work = rel["work"]
            work["relations"] = [r for r in work["relations"] if r.get("type") not in credits]
    return recording


class FakeMetadata(dict):
    """Picard's Metadata as the plugin's hierarchy.py uses it, recording what it deletes."""

    def __init__(self):
        super().__init__()
        self.deleted = set()

    def __setitem__(self, name, values):
        self.deleted.discard(name)
        super().__setitem__(name, values)

    def getall(self, name):
        return list(self.get(name, []))

    def delete(self, name):
        self.pop(name, None)
        self.deleted.add(name)


def read_manifest() -> PluginManifest:
    with (ROOT / "MANIFEST.toml").open("rb") as manifest_file:
        return PluginManifest("work_hierarchy", manifest_file)


def installed_plugin(plugins_dir: Path) -> Plugin:
    """The plugin as Picard has it once installed from git, but loaded in place.

    Picard installs a plugin in a directory named after it and its UUID, which
    is also its module name, picard.plugins.<directory>. A link with that name
    to the repository gives the plugin the same name in the tests.
    """
    link = plugins_dir / get_plugin_directory_name(read_manifest())
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(ROOT, target_is_directory=True)
    plugin = Plugin(plugins_dir, link.name)
    plugin.read_manifest()
    assert plugin.uuid
    return plugin


def start_album_load(release: dict):
    """Load a release into a real Album as if the web service returned it.

    Returns once the release is parsed; the plugin's work lookups are left
    queued on the fake web service.
    """
    from picard.album import Album
    from picard.metadata import Metadata

    album = Album(release["id"])
    # The state Album.load() sets up before requesting the release.
    album._new_metadata = Metadata()
    album._new_tracks = []
    album.loaded = False
    album.add_task("release_metadata", TaskType.CRITICAL, "Release metadata")
    album._load_request = object()
    album._release_request_finished(release, None, None)
    return album
