"""Lightweight HTTP API built on the stdlib http.server.

Endpoints
---------
GET  /healthz                          → liveness / readiness probe
GET  /api/v1/services                  → list services in the catalog
GET  /api/v1/results/<service>         → raw crawler results for a service
GET  /api/v1/scorecards                → scorecards for all services
GET  /api/v1/scorecards/<service>      → scorecard for a single service
POST /api/v1/crawl                     → trigger a full crawl (on-demand)
POST /api/v1/crawl/<service>           → trigger crawl for one service
POST /api/v1/score                     → trigger scoring (on-demand)
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import asdict
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

from sre_readiness.catalog.service_catalog import ServiceCatalog
from sre_readiness.checks.registry import CHECKERS
from sre_readiness.crawlers.registry import CRAWLERS
from sre_readiness.scoring.engine import ScoreEngine
from sre_readiness.storage.store import InMemoryStore
from sre_readiness.telemetry import emit_scorecards


_store = InMemoryStore()
_engine = ScoreEngine(crawlers=CRAWLERS, checkers=CHECKERS, store=_store)
_services: list = []
_scorecards: list = []


def _catalog_path() -> Path:
    return Path(
        os.environ.get(
            "CATALOG_PATH",
            Path(__file__).resolve().parent.parent.parent / "sample_data" / "services.json",
        )
    )


def _load_services() -> list:
    global _services
    _services = ServiceCatalog(_catalog_path()).load()
    return _services


def _serialize(obj: Any) -> Any:
    """Convert dataclasses / enums to JSON-safe dicts."""
    if hasattr(obj, "__dataclass_fields__"):
        d = asdict(obj)
        return d
    if hasattr(obj, "value"):
        return obj.value
    return obj


class _Handler(BaseHTTPRequestHandler):

    # ── routing ──────────────────────────────────────────────────────────

    def do_GET(self) -> None:
        if self.path == "/healthz":
            return self._json(200, {"status": "ok"})

        if self.path == "/api/v1/services":
            services = _services or _load_services()
            return self._json(200, [_serialize(s) for s in services])

        m = re.match(r"^/api/v1/results/([^/]+)$", self.path)
        if m:
            results = _store.get_all_for_service(m.group(1))
            return self._json(200, [_serialize(r) for r in results])

        if self.path == "/api/v1/scorecards":
            return self._json(200, [_serialize(sc) for sc in _scorecards])

        m = re.match(r"^/api/v1/scorecards/([^/]+)$", self.path)
        if m:
            name = m.group(1)
            match = [sc for sc in _scorecards if sc.service_name == name]
            if not match:
                return self._json(404, {"error": f"no scorecard for '{name}'"})
            return self._json(200, _serialize(match[0]))

        self._json(404, {"error": "not found"})

    def do_POST(self) -> None:
        global _scorecards

        if self.path == "/api/v1/crawl":
            services = _services or _load_services()
            _engine.crawl(services)
            return self._json(200, {
                "crawled": len(services),
                "crawlers": list(CRAWLERS.keys()),
            })

        m = re.match(r"^/api/v1/crawl/([^/]+)$", self.path)
        if m:
            name = m.group(1)
            services = _services or _load_services()
            targets = [s for s in services if s.name == name]
            if not targets:
                return self._json(404, {"error": f"service '{name}' not in catalog"})
            _engine.crawl(targets)
            return self._json(200, {"crawled": name, "crawlers": list(CRAWLERS.keys())})

        if self.path == "/api/v1/score":
            services = _services or _load_services()
            _scorecards = _engine.score(services)
            emit_scorecards(_scorecards, services)
            return self._json(200, [_serialize(sc) for sc in _scorecards])

        self._json(404, {"error": "not found"})

    # ── helpers ──────────────────────────────────────────────────────────

    def _json(self, status: int, body: Any) -> None:
        payload = json.dumps(body, default=str).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt: str, *args: Any) -> None:
        # Quieter logs — one-liner per request
        print(f"[api] {args[0]} {args[1]}")


def serve(port: int | None = None) -> None:
    """Start the HTTP API server."""
    port = port or int(os.environ.get("API_PORT", "8080"))
    _load_services()
    for c in CRAWLERS.values():
        c.initialize_clients()
    server = HTTPServer(("0.0.0.0", port), _Handler)
    print(f"SRE Readiness API listening on :{port}")
    server.serve_forever()
