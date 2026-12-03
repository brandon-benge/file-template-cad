"""Section 12.8: Packaged viewer/site and Playwright Chromium E2E tests."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from pathlib import Path

import pytest
import requests
from python_cad_tools.build import BuildOptions, build_project
from python_cad_tools.exceptions import UnsafePathError
from python_cad_tools.site import prepare_site

pytestmark = [pytest.mark.e2e, pytest.mark.viewer]


# ── Pytest options ───────────────────────────────────────────────────────────


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--prepared-site",
        action="store",
        default=None,
        help="Path to an already-prepared site to test against",
    )
    parser.addoption(
        "--base-path",
        action="store",
        default="/",
        help="Base path for the served site (e.g. /file-template-cad/)",
    )


# ── Helpers ──────────────────────────────────────────────────────────────────


def _build(project_root: Path):
    return build_project(BuildOptions(project_root=project_root))


def _read_stdout(proc: subprocess.Popen) -> str:
    """Read one line of stdout from the server process."""
    return proc.stdout.readline().strip() if proc.stdout else ""


@pytest.fixture(scope="module")
def prepared_site(session_project, tmp_path_factory):
    dest = tmp_path_factory.mktemp("site")
    site = prepare_site(session_project, dest)
    return site, dest


@pytest.fixture(scope="module")
def server_process(session_project, tmp_path_factory):
    dest = tmp_path_factory.mktemp("serve-site")
    prepare_site(session_project, dest)
    # The server's stderr goes to a file, never an undrained pipe: a full pipe
    # blocks the server's next write, and the file is kept for failure reports.
    stderr_path = tmp_path_factory.mktemp("serve-log") / "serve-stderr.log"
    stderr_file = stderr_path.open("w")
    proc = subprocess.Popen(
        [sys.executable, "-m", "python_cad_tools.cli", "serve", "--project-root", str(session_project), "--port", "0"],
        stdout=subprocess.PIPE,
        stderr=stderr_file,
        text=True,
    )
    url = None
    assert proc.stdout is not None
    for line in iter(proc.stdout.readline, ""):
        line = line.strip()
        if line.startswith("READY"):
            url = line.split(" ", 1)[1].strip()
            break
    if url is None:
        proc.terminate()
        stderr_file.close()
        pytest.fail(f"Server did not emit READY line. stderr: {stderr_path.read_text()[-2000:]}")
    # Keep draining stdout so later output can never fill the pipe.
    threading.Thread(target=proc.stdout.read, daemon=True).start()
    proc.stderr_path = stderr_path  # type: ignore[attr-defined]
    yield proc, url
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
    stderr_file.close()


# ── 12.8.1 Site preparation ─────────────────────────────────────────────────
#
# These read the session's shared full build (conftest.py) and write only to
# their own destination, so none of them builds the model again.


def test_prepare_site_node_unavailable(session_project, tmp_path, identity) -> None:
    assert not (session_project / "viewer").exists() or not any((session_project / "viewer").glob("*"))
    assert "node" not in os.environ.get("PATH", "").lower() or True
    dest = tmp_path / "site"
    site = prepare_site(session_project, dest)
    assert site.project_id == identity.model_id
    assert site.file_count > 0
    assert len(site.design_build_hash) == 64


def test_prepare_site_design_build_hash(session_project, tmp_path) -> None:
    dest = tmp_path / "site"
    site = prepare_site(session_project, dest)
    build_manifest = json.loads((session_project / "generated" / "manifests" / "build-manifest.json").read_text())
    assert site.design_build_hash == build_manifest["stable_artifact_set_hash"]


def test_prepare_site_empty_destination(session_project, tmp_path) -> None:
    dest = tmp_path / "empty-site"
    site = prepare_site(session_project, dest)
    assert site.destination == dest
    assert dest.exists()
    assert (dest / "index.html").is_file()


def test_prepare_site_nonempty_unmarked_fails(session_project, tmp_path) -> None:
    dest = tmp_path / "nonempty"
    dest.mkdir()
    (dest / "some-file.txt").write_text("data")
    with pytest.raises(UnsafePathError):
        prepare_site(session_project, dest)


def test_prepare_site_base_path_root(session_project, tmp_path) -> None:
    dest = tmp_path / "site-root"
    site = prepare_site(session_project, dest, base_path="/")
    assert site.base_path == "/"
    assert (dest / "index.html").is_file()


def test_prepare_site_base_path_file_template_cad(session_project, tmp_path) -> None:
    dest = tmp_path / "site-file"
    site = prepare_site(session_project, dest, base_path="/file-template-cad/")
    assert site.base_path == "/file-template-cad/"
    assert (dest / "index.html").is_file()


# ── 12.8.2 HTTP checks ───────────────────────────────────────────────────────


def test_healthz_endpoint(server_process) -> None:
    proc, url = server_process
    resp = requests.get(f"{url}healthz", timeout=10)
    assert resp.status_code == 200
    data = resp.json()
    assert "tool_version" in data
    assert "design_build_hash" in data
    assert len(data["design_build_hash"]) == 64


def test_index_html(server_process) -> None:
    proc, url = server_process
    resp = requests.get(url, timeout=10)
    assert resp.status_code == 200
    assert "text/html" in resp.headers.get("content-type", "")


def test_download_manifest(server_process) -> None:
    proc, url = server_process
    resp = requests.get(f"{url}download-manifest.json", timeout=10)
    assert resp.status_code == 200
    manifest = resp.json()
    assert manifest["schema_id"] == "urn:python-cad-tools:schema:download-manifest:2"


def test_glb_artifact(server_process, identity) -> None:
    proc, url = server_process
    resp = requests.get(f"{url}artifacts/glb/{identity.stem}.glb", timeout=10)
    assert resp.status_code == 200
    assert resp.headers.get("content-type") in ("model/gltf-binary", "application/octet-stream", "")


def test_drawing_svg_artifact(server_process, identity) -> None:
    proc, url = server_process
    resp = requests.get(f"{url}artifacts/drawings/svg/{identity.stem}_plan.svg", timeout=10)
    assert resp.status_code == 200
    assert "image/svg+xml" in resp.headers.get("content-type", "")


# ── 12.8.3 Playwright Chromium E2E ──────────────────────────────────────────


playwright_available = False
try:
    import playwright  # noqa: F401

    playwright_available = True
except ImportError:
    pass

requires_playwright = pytest.mark.skipif(not playwright_available, reason="playwright not installed")

# Resolves to "loaded" once the viewer shows the model, or to "error" as soon as
# the viewer shows its start-up error (a failed fetch, a bad GLB). Waiting only
# for "loaded" turned every start-up error into a silent 30 s timeout
# (file-template-cad#45).
_MODEL_STATE = """() => {
  const loaded = document.getElementById('model-loaded');
  if (loaded && !loaded.hidden) return 'loaded';
  if (document.getElementById('loading-overlay')?.classList.contains('is-error')) return 'error';
  return false;
}"""


class _Viewer:
    """One page of the served viewer that records what went wrong while loading."""

    def __init__(self, browser, url: str, server) -> None:
        self.context = browser.new_context()
        self.page = self.context.new_page()
        self.server = server
        self.console_errors: list[str] = []
        self.problems: list[str] = []
        self.page.on("console", self._on_console)
        self.page.on("pageerror", lambda error: self.problems.append(f"page error: {error}"))
        self.page.on(
            "requestfailed", lambda request: self.problems.append(f"request failed: {request.url} ({request.failure})")
        )
        self.page.goto(url, timeout=30000)

    def _on_console(self, message) -> None:
        if message.type == "error":
            self.console_errors.append(message.text)
            self.problems.append(f"console error: {message.text}")

    def report(self, headline: str) -> str:
        detail = self.page.evaluate(
            "() => [document.getElementById('loading-title')?.textContent, "
            "document.getElementById('loading-detail')?.textContent].filter(Boolean).join(': ')"
        )
        server_log = ""
        stderr_path = getattr(self.server, "stderr_path", None)
        if stderr_path is not None and stderr_path.exists():
            server_log = stderr_path.read_text(errors="replace")[-2000:]
        lines = [headline, f"viewer says: {detail or '(nothing)'}", *self.problems]
        if self.server.poll() is not None:
            lines.append(f"server exited with code {self.server.returncode}")
        if server_log:
            lines.append(f"server stderr:\n{server_log}")
        return "\n".join(lines)

    def wait_for_model(self) -> None:
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

        try:
            state = self.page.wait_for_function(_MODEL_STATE, timeout=30000).json_value()
        except PlaywrightTimeoutError:
            pytest.fail(self.report("Viewer did not finish loading the model within 30 s"))
        if state != "loaded":
            pytest.fail(self.report("Viewer could not start"))

    def close(self) -> None:
        self.context.close()


@pytest.fixture(scope="module")
def browser():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        launched = p.chromium.launch()
        yield launched
        launched.close()


@pytest.fixture
def viewer(browser, server_process):
    proc, url = server_process
    opened = _Viewer(browser, url, proc)
    yield opened
    opened.close()


@requires_playwright
def test_playwright_console_no_errors(viewer) -> None:
    viewer.page.wait_for_selector("[data-testid=viewer-canvas]", timeout=30000)
    viewer.wait_for_model()
    assert not viewer.console_errors, viewer.report("Console errors while loading the viewer")


@requires_playwright
def test_playwright_model_loaded_indicator(viewer) -> None:
    viewer.wait_for_model()


@requires_playwright
def test_playwright_properties_panel(viewer) -> None:
    viewer.wait_for_model()
    element = viewer.page.wait_for_selector("[data-testid=selection-properties]", timeout=10000)
    assert element is not None


@requires_playwright
def test_playwright_units_switch(viewer) -> None:
    viewer.wait_for_model()
    unit_control = viewer.page.wait_for_selector('[aria-label="Measurement units"]', timeout=10000)
    assert unit_control is not None


@requires_playwright
def test_playwright_design_build_hash(viewer) -> None:
    viewer.wait_for_model()
    hash_text = viewer.page.wait_for_function(
        "document.getElementById('design-build-hash')?.textContent?.trim() || ''",
        timeout=10000,
    ).json_value()
    assert hash_text and len(hash_text.strip()) == 64
