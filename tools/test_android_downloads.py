"""The Android libc download falls back on connection failures and checks either source's hash."""

import hashlib
import subprocess

import pytest

from tools import android_build


@pytest.mark.parametrize("fallback", [False, True])
def test_musl_download(tmp_path, monkeypatch, fallback):
    archive = tmp_path / "musl.tar.gz"
    content = b"the pinned archive"
    monkeypatch.setattr(android_build, "MUSL_SHA256", hashlib.sha256(content).hexdigest())
    urls = []

    def download(command, check):
        urls.append(command[-1])
        if fallback and len(urls) == 1:
            archive.write_bytes(b"partial download")
            raise subprocess.CalledProcessError(28, command)
        archive.write_bytes(content)

    monkeypatch.setattr(android_build.subprocess, "run", download)
    android_build.download_musl(archive)
    assert urls == ([android_build.MUSL_URL, android_build.MUSL_MIRROR_URL] if fallback else
                    [android_build.MUSL_URL])
    assert archive.read_bytes() == content


def test_musl_bad_hash_is_refused(tmp_path, monkeypatch):
    archive = tmp_path / "musl.tar.gz"
    monkeypatch.setattr(android_build.subprocess, "run", lambda *args, **kwargs: archive.write_bytes(b"wrong archive"))
    with pytest.raises(SystemExit, match="not the pinned"):
        android_build.download_musl(archive)
    assert not archive.exists()


def test_musl_both_sources_unavailable(tmp_path, monkeypatch):
    def unavailable(command, check):
        raise subprocess.CalledProcessError(28, command)

    monkeypatch.setattr(android_build.subprocess, "run", unavailable)
    with pytest.raises(subprocess.CalledProcessError) as error:
        android_build.download_musl(tmp_path / "musl.tar.gz")
    assert error.value.cmd[-1] == android_build.MUSL_MIRROR_URL
