"""Per-trip external request counters. Never store credentials, URLs, or request/response bodies."""
import asyncio
import logging
import re
import sqlite3
from contextlib import closing, contextmanager
from contextvars import ContextVar

import httpx

from . import store

_active_trip: ContextVar[str | None] = ContextVar("metered_trip", default=None)
log = logging.getLogger(__name__)
AMAP_SERVICES = {
    "/v3/weather/weatherInfo": "weather",
    "/v3/place/text": "poi_search",
    "/v3/place/detail": "poi_detail",
    "/v3/place/around": "nearby",
    "/v3/geocode/geo": "geocode",
    "/v3/direction/transit/integrated": "transit",
    "/v3/direction/driving": "driving",
    "/v3/direction/walking": "walking",
    "/v3/direction/bicycling": "cycling",
    "/v4/direction/bicycling": "cycling",
}


@contextmanager
def scope(trip_id: str):
    token = _active_trip.set(trip_id)
    try:
        yield
    finally:
        _active_trip.reset(token)


def active() -> bool:
    return _active_trip.get() is not None


def model_name(value):
    return value if isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_./:@+-]{0,95}", value) else "other"


def _add(provider, service, *, attempts=0, ok=0, samples=0, prompt=0, completion=0):
    trip_id = _active_trip.get()
    if not trip_id:
        return
    try:
        # Short lock wait: metering must not hold up the planner when storage is busy.
        with closing(sqlite3.connect(store.DB.as_uri()+"?mode=rw", uri=True, timeout=.2)) as con, con:
            con.execute("PRAGMA foreign_keys=ON")
            con.execute("""INSERT INTO plan_meter_totals
                (trip_id,provider,service,attempts,ok,usage_samples,input_tokens,output_tokens)
                SELECT trip_id,?,?,?,?,?,?,? FROM plan_meter_runs WHERE trip_id=?
                ON CONFLICT(trip_id,provider,service) DO UPDATE SET
                attempts=attempts+excluded.attempts, ok=ok+excluded.ok,
                usage_samples=usage_samples+excluded.usage_samples,
                input_tokens=input_tokens+excluded.input_tokens,output_tokens=output_tokens+excluded.output_tokens
                """,(provider,service,attempts,ok,samples,prompt,completion,trip_id))
    except sqlite3.Error:
        log.warning("Unable to persist a planning usage counter")


def _failure(provider, service, reason):
    trip_id = _active_trip.get()
    if not trip_id:
        return
    try:
        with closing(sqlite3.connect(store.DB.as_uri()+"?mode=rw", uri=True, timeout=.2)) as con, con:
            con.execute("PRAGMA foreign_keys=ON")
            con.execute("""INSERT INTO plan_meter_failures(trip_id,provider,service,reason,count)
                SELECT trip_id,?,?,?,1 FROM plan_meter_runs WHERE trip_id=?
                ON CONFLICT(trip_id,provider,service,reason) DO UPDATE SET count=count+1
                """, (provider,service,reason,trip_id))
    except sqlite3.Error:
        log.warning("Unable to persist a planning usage failure")


def http_reason(status):
    return f"http_{status}" if type(status) is int and 100 <= status <= 599 else "unexpected_response"


def amap_reason(data):
    code = str(data.get("infocode", "")) if isinstance(data, dict) else ""
    return f"amap_{code}" if re.fullmatch("[0-9]{5}",code) and code != "10000" else "unexpected_response"


def exception_reason(exc):
    if isinstance(exc, (asyncio.TimeoutError, TimeoutError, httpx.TimeoutException)):
        return "timeout"
    if isinstance(exc, asyncio.CancelledError):
        return "cancelled"
    if isinstance(exc, httpx.HTTPStatusError):
        return http_reason(exc.response.status_code)
    if isinstance(exc, httpx.TransportError):
        return "network_error"
    if isinstance(exc, (ValueError, UnicodeError, AttributeError)):
        return "invalid_response"
    return "unexpected_response"


class Attempt:
    def __init__(self):
        self.success = False
        self.reason = None

    def ok(self):
        self.success = True

    def fail(self, reason):
        self.reason = reason


@contextmanager
def attempt(provider, service):
    """Count each dispatched attempt and its sanitized outcome, including retries."""
    counted = active()
    if counted:
        _add(provider, service, attempts=1)
    result = Attempt()
    try:
        yield result
    except BaseException as exc:
        if counted:
            _failure(provider, service, result.reason or exception_reason(exc))
        raise
    else:
        if counted:
            if result.success:
                _add(provider, service, ok=1)
            else:
                _failure(provider, service, result.reason or "unexpected_response")


def _model_transport_failure(request, exc, *, stream=False):
    name = model_name(request.extensions.get("ot_planning_model"))
    reason = exception_reason(exc)
    _failure("model", name, f"stream_{reason}" if stream else reason)


class _MeteredStream(httpx.SyncByteStream):
    def __init__(self, stream, request):
        self.inner = stream
        self.request = request

    def __iter__(self):
        try:
            yield from self.inner
        except httpx.TransportError as exc:
            _model_transport_failure(self.request, exc, stream=True)
            raise

    def close(self):
        self.inner.close()


class ModelTransport(httpx.HTTPTransport):
    def handle_request(self, request):
        if not active():
            return super().handle_request(request)
        try:
            response = super().handle_request(request)
        except httpx.TransportError as exc:
            _model_transport_failure(request, exc)
            raise
        if response.is_success:
            response.stream = _MeteredStream(response.stream, request)
        return response


def model_request(request):
    # Attach only a sanitized model identifier; this hook runs for every SDK retry.
    if not active():
        return
    service = model_name(request.extensions.get("ot_planning_model"))
    _add("model", service, attempts=1)


def model_response(response):
    if not active():
        return
    service = model_name(response.request.extensions.get("ot_planning_model"))
    if response.is_success:
        _add("model", service, ok=1)
    else:
        _failure("model", service, http_reason(response.status_code))


def model_usage(model, usage):
    if not active() or usage is None:
        return
    prompt = getattr(usage, "prompt_tokens", None)
    completion = getattr(usage, "completion_tokens", None)
    if all(type(n) is int and 0 <= n <= 10**12 for n in (prompt, completion)):
        _add("model", model_name(model), samples=1, prompt=prompt, completion=completion)


def read(trip_id):
    with store.connection() as con:
        row = con.execute("""SELECT t.status,r.trip_id AS tracked FROM trips t
            LEFT JOIN plan_meter_runs r ON r.trip_id=t.id WHERE t.id=?""", (trip_id,)).fetchone()
        if not row:
            return None
        rows = con.execute("""SELECT provider,service,attempts,ok,usage_samples,input_tokens,output_tokens
            FROM plan_meter_totals WHERE trip_id=? ORDER BY provider,service""", (trip_id,)).fetchall()
        failures = con.execute("""SELECT provider,service,reason,count FROM plan_meter_failures
            WHERE trip_id=? ORDER BY count DESC,reason""",(trip_id,)).fetchall()
    indexed = {}
    for item in failures:
        indexed.setdefault((item["provider"],item["service"]),[]).append(
            {"code":item["reason"],"count":item["count"]})
    return {"tracked": row["tracked"] is not None, "status": row["status"],
            "services": [{**dict(item),"failures":indexed.get((item["provider"],item["service"]),[])}
                         for item in rows]}
