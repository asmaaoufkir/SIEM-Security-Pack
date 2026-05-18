"""HTTP sender to Logstash with retry & batching."""

from __future__ import annotations

import json
import logging
import time
from typing import Iterable

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

log = logging.getLogger(__name__)


class LogstashSender:
    def __init__(self, host: str, port: int, *, batch_size: int = 100,
                 timeout: int = 10):
        self.url = f"http://{host}:{port}"
        self.batch_size = batch_size
        self.timeout = timeout
        self.session = self._build_session()

    @staticmethod
    def _build_session() -> requests.Session:
        s = requests.Session()
        retry = Retry(
            total=10,
            backoff_factor=1.5,
            status_forcelist=(500, 502, 503, 504),
            allowed_methods=("POST",),
        )
        s.mount("http://", HTTPAdapter(max_retries=retry))
        return s

    def wait_for_ready(self, max_wait: int = 180) -> None:
        """Poll Logstash until it accepts connections."""
        deadline = time.time() + max_wait
        while time.time() < deadline:
            try:
                # Logstash http input accepts POST; a GET returns 405 (still up).
                r = self.session.get(self.url, timeout=2)
                if r.status_code in (200, 405, 400):
                    log.info("Logstash is up at %s", self.url)
                    return
            except requests.RequestException:
                pass
            time.sleep(2)
        raise RuntimeError(f"Logstash not ready after {max_wait}s")

    def send_one(self, event: dict) -> None:
        try:
            r = self.session.post(self.url, json=event, timeout=self.timeout)
            if r.status_code >= 400:
                log.warning("Send failed status=%s body=%s", r.status_code, r.text[:200])
        except requests.RequestException as e:
            log.error("Send error: %s", e)

    def send_batch(self, events: Iterable[dict]) -> int:
        """Send a list of events. Returns count sent."""
        count = 0
        buf: list[dict] = []
        for ev in events:
            buf.append(ev)
            if len(buf) >= self.batch_size:
                self._flush(buf)
                count += len(buf)
                buf = []
        if buf:
            self._flush(buf)
            count += len(buf)
        return count

    def _flush(self, buf: list[dict]) -> None:
        # Logstash http input handles one event per POST. Send them serially
        # but reuse the connection.
        for ev in buf:
            try:
                self.session.post(self.url, json=ev, timeout=self.timeout)
            except requests.RequestException as e:
                log.error("Flush error: %s", e)
