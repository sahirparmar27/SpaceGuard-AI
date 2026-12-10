"""Comprehensive unit and integration tests for SpaceGuard AI backend."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import json

from fastapi.testclient import TestClient
import httpx
import pytest
import respx

from app.config import Settings
from app.db.database import DatabaseManager, normalize_utc_iso
from app.engine.classification import normalize_donki_events, normalize_noaa_alerts
from app.engine.explainer import explain_geomagnetic_condition, explain_solar_flare
from app.engine.impact_mapping import (
    map_geomagnetic_impacts,
    map_radio_blackout_impacts,
    map_unclassified_impacts,
)
from app.engine.severity import (
    compute_simplified_dashboard_status,
    flare_class_to_r_scale,
    kp_to_g_scale,
    parse_noaa_alert_scale,
    xray_flux_to_flare_class,
)
from app.main import create_app
from app.services.http_client import sanitize_error_text


def _iso_hours_ago(hours: int) -> str:
    dt = datetime.now(timezone.utc) - timedelta(hours=hours)
    return dt.strftime("%Y-%m-%d %H:%M:%S.000")


def _iso_z_hours_ago(hours: int) -> str:
    dt = datetime.now(timezone.utc) - timedelta(hours=hours)
    return dt.strftime("%Y-%m-%dT%H:%MZ")


def _build_test_settings(tmp_path: Path, nasa_key: str = "SUPER_SECRET_TEST_KEY") -> Settings:
    return Settings(
        spaceguard_env="test",
        nasa_api_key=nasa_key,
        spaceguard_db_path=str(tmp_path / "test_spaceguard.db"),
        spaceguard_cache_ttl_seconds=120,
        spaceguard_request_timeout_seconds=5.0,
        spaceguard_max_retries=0,
    )


def _mock_all_upstream(respx_mock: respx.MockRouter) -> None:
    t1 = _iso_hours_ago(4)
    t2 = _iso_hours_ago(2)
    t3 = _iso_hours_ago(1)

    respx_mock.get("https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json").mock(
        return_value=httpx.Response(
            200,
            json=[
                {"time_tag": t1, "Kp": 3.33, "a_running": 18, "station_count": 8},
                {"time_tag": t2, "Kp": 5.33, "a_running": 56, "station_count": 8},
            ],
        )
    )
    respx_mock.get("https://services.swpc.noaa.gov/json/rtsw/rtsw_wind_1m.json").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "time_tag": t3,
                    "active": True,
                    "source": "SOLAR1",
                    "proton_density": 8.4,
                    "proton_speed": 565.0,
                    "proton_temperature": 155000,
                },
                {
                    "time_tag": t2,
                    "active": True,
                    "source": "SOLAR1",
                    "proton_density": None,
                    "proton_speed": None,
                    "proton_temperature": None,
                },
                {
                    "time_tag": t1,
                    "active": True,
                    "source": "SOLAR1",
                    "proton_density": 6.2,
                    "proton_speed": 490.5,
                    "proton_temperature": 120000,
                },
            ],
        )
    )
    respx_mock.get("https://services.swpc.noaa.gov/json/rtsw/rtsw_mag_1m.json").mock(
        return_value=httpx.Response(
            200,
            json=[
                {"time_tag": t3, "active": True, "source": "SOLAR1", "bz_gsm": -8.2, "bt": 9.0},
                {"time_tag": t1, "active": True, "source": "SOLAR1", "bz_gsm": -6.4, "bt": 7.1},
            ],
        )
    )
    respx_mock.get("https://services.swpc.noaa.gov/json/goes/primary/xrays-7-day.json").mock(
        return_value=httpx.Response(
            200,
            json=[
                {"time_tag": t1, "satellite": 16, "flux": 1.2e-7, "energy": "0.05-0.4nm"},
                {"time_tag": t1, "satellite": 16, "flux": 2.4e-6, "energy": "0.1-0.8nm"},
                {"time_tag": t3, "satellite": 16, "flux": 1.5e-5, "energy": "0.1-0.8nm"},
            ],
        )
    )
    respx_mock.get("https://services.swpc.noaa.gov/json/goes/primary/xray-flares-7-day.json").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "begin_time": _iso_z_hours_ago(3),
                    "max_time": _iso_z_hours_ago(2),
                    "end_time": _iso_z_hours_ago(1),
                    "max_class": "C2.4",
                    "satellite": 18,
                    "max_xrlong": 2.4e-6,
                }
            ],
        )
    )
    respx_mock.get("https://services.swpc.noaa.gov/products/alerts.json").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "product_id": "WATA50",
                    "issue_datetime": t3,
                    "message": "Space Weather Message Code: WATA50\nWATCH: Geomagnetic Storm Category G3 Predicted",
                }
            ],
        )
    )
    respx_mock.get("https://services.swpc.noaa.gov/products/noaa-scales.json").mock(
        return_value=httpx.Response(
            200,
            json={
                "0": {
                    "DateStamp": "2026-12-09",
                    "TimeStamp": "05:00:00",
                    "R": {"Scale": "1", "Text": "minor"},
                    "S": {"Scale": "0", "Text": "none"},
                    "G": {"Scale": "1", "Text": "minor"},
                }
            },
        )
    )

    flr_time = _iso_z_hours_ago(3)
    cme_time = _iso_z_hours_ago(5)
    gst_time = _iso_z_hours_ago(2)
    ips_time = _iso_z_hours_ago(6)
    hss_time = _iso_z_hours_ago(8)

    respx_mock.get("https://api.nasa.gov/DONKI/FLR").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "flrID": "2026-12-09T02:00:00-FLR-001",
                    "beginTime": flr_time,
                    "peakTime": flr_time,
                    "endTime": _iso_z_hours_ago(2),
                    "classType": "M2.5",
                    "sourceLocation": "S15W20",
                    "activeRegionNum": 3912,
                    "link": "https://kauai.ccmc.gsfc.nasa.gov/DONKI/view/FLR/1",
                }
            ],
        )
    )
    respx_mock.get("https://api.nasa.gov/DONKI/CME").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "activityID": "2026-12-09T00:00:00-CME-001",
                    "startTime": cme_time,
                    "sourceLocation": "S15W20",
                    "cmeAnalyses": [
                        {"isMostAccurate": True, "speed": 740, "halfAngle": 35, "type": "C"}
                    ],
                }
            ],
        )
    )
    respx_mock.get("https://api.nasa.gov/DONKI/GST").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "gstID": "2026-12-09T03:00:00-GST-001",
                    "startTime": gst_time,
                    "allKpIndex": [{"observedTime": gst_time, "kpIndex": 5.33}],
                }
            ],
        )
    )
    respx_mock.get("https://api.nasa.gov/DONKI/IPS").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "activityID": "2026-12-09T01:00:00-IPS-001",
                    "eventTime": ips_time,
                    "location": "Earth",
                }
            ],
        )
    )
    respx_mock.get("https://api.nasa.gov/DONKI/HSS").mock(
        return_value=httpx.Response(
            200,
            json=[{"hssID": "2026-12-08T22:00:00-HSS-001", "eventTime": hss_time}],
        )
    )


def test_timestamp_normalization_and_invalid_timestamps():
    assert normalize_utc_iso("2026-12-09 05:30:00.000") == "2026-12-09T05:30:00+00:00".replace("+00:00", "Z")
    assert normalize_utc_iso("2026-12-09T05:30Z") == "2026-12-09T05:30:00Z"
    assert normalize_utc_iso("not-a-timestamp") is None
    assert normalize_utc_iso("") is None
    assert normalize_utc_iso(None) is None


def test_severity_classification_and_unclassified():
    assert kp_to_g_scale(3.0) == 0
    assert kp_to_g_scale(5.0) == 1
    assert kp_to_g_scale(7.3) == 3
    assert kp_to_g_scale(9.0) == 5
    assert kp_to_g_scale(None) is None

    assert flare_class_to_r_scale("C4.5") == 0
    assert flare_class_to_r_scale("M1.2") == 1
    assert flare_class_to_r_scale("M6.8") == 2
    assert flare_class_to_r_scale("X2.0") == 3
    assert flare_class_to_r_scale("X15.0") == 4
    assert flare_class_to_r_scale("X25.0") == 5
    assert flare_class_to_r_scale("unknown") is None

    assert xray_flux_to_flare_class(2.4e-6) == "C2.4"
    assert xray_flux_to_flare_class(1.5e-5) == "M1.5"

    scale, info_type = parse_noaa_alert_scale("WATCH: Geomagnetic Storm Category G3 Predicted")
    assert scale == "G3"
    assert info_type == "Forecast"

    unclassified_scale, obs_type = parse_noaa_alert_scale("SUMMARY: Electron 2MeV Integral Flux exceeded")
    assert unclassified_scale == "Not classified"
    assert obs_type == "Observed"

    status, _ = compute_simplified_dashboard_status(None, None, None, None, None)
    assert status == "Unavailable"


def test_impact_explanation_rules_never_overclaim():
    # R2 flare should not claim power grid disruption
    flare_impacts = map_radio_blackout_impacts(2)
    power = next(i for i in flare_impacts if i.sector == "Power Infrastructure")
    hf = next(i for i in flare_impacts if i.sector == "High-Frequency Radio Communication")
    assert power.relevance == "None expected"
    assert "Possible" in hf.relevance

    # G3 explanation should mention possible impacts and uncertainty, never guaranteed outages
    g3_exp = explain_geomagnetic_condition(
        g_level=3,
        kp_value=7.0,
        observed_or_forecast="Observed",
        source_reference="NOAA SWPC",
    )
    assert "G3" in g3_exp.official_classification
    assert "possible" in g3_exp.simple_explanation.lower()
    assert "depend on" in g3_exp.simple_explanation.lower()
    assert "will cause an outage" not in g3_exp.simple_explanation.lower()

    # Unclassified CME/HSS events remain "Not applicable / Unclassified"
    unclassified = map_unclassified_impacts("No official scale")
    assert all(i.relevance == "Not applicable / Unclassified" for i in unclassified)

    # Solar flare without classType gets "Not classified"
    no_class = explain_solar_flare(class_type=None, source_location=None, source_reference="DONKI")
    assert no_class.official_classification == "Not classified"


def test_missing_data_handling_in_normalization():
    events = normalize_donki_events(
        {
            "FLR": [{"flrID": "bad-ts", "beginTime": "invalid", "classType": ""}],
            "CME": [{"activityID": "cme-1", "startTime": "2026-12-09T01:00Z", "cmeAnalyses": []}],
        },
        retrieved_at="2026-12-09T05:00:00Z",
    )
    assert len(events) == 2
    assert events[0].official_classification == "Not classified"
    assert events[1].official_classification == "Not classified"

    alerts = normalize_noaa_alerts(
        [{"product_id": "ALT1", "issue_datetime": "invalid-dt", "message": "ALERT: Geomagnetic K-index of 5"}],
        retrieved_at="2026-12-09T05:00:00Z",
    )
    assert len(alerts) == 1
    assert alerts[0].issue_datetime is None


def test_credential_security_redaction():
    leaked = "Error requesting https://api.nasa.gov/DONKI/FLR?startDate=2026-12-01&api_key=MY_SECRET_12345"
    redacted = sanitize_error_text(leaked)
    assert "MY_SECRET_12345" not in redacted
    assert "api_key=[REDACTED]" in redacted


def test_api_integration_filtering_and_history_gaps(tmp_path: Path):
    settings = _build_test_settings(tmp_path, nasa_key="SECRET_DONKI_KEY_999")
    app = create_app(settings)

    with respx.mock(assert_all_called=False) as respx_mock:
        _mock_all_upstream(respx_mock)
        with TestClient(app) as client:
            # 0. Root path redirects cleanly to Swagger API docs
            root_resp = client.get("/", follow_redirects=False)
            assert root_resp.status_code in (302, 307)
            assert root_resp.headers["location"] == "/docs"

            # 1. Health endpoint does not expose raw key
            health = client.get("/api/health")
            assert health.status_code == 200
            assert health.json()["nasa_api_key_configured"] is True
            assert "SECRET_DONKI_KEY_999" not in health.text

            # 2. Overview endpoint
            overview = client.get("/api/overview")
            assert overview.status_code == 200
            data = overview.json()
            assert data["overall_status"] == "Storm conditions"
            assert data["data_freshness"] == "live"
            assert data["latest_alert"]["parsed_scale"] == "G3"
            assert data["latest_alert"]["information_type"] == "Forecast"
            assert "SECRET_DONKI_KEY_999" not in overview.text

            # 3. Events filtering
            flares = client.get("/api/events?category=Solar%20Flare")
            assert flares.status_code == 200
            assert flares.json()["total_count"] == 1
            assert flares.json()["events"][0]["official_classification"] == "M2.5"

            cmes = client.get("/api/events?category=Coronal%20Mass%20Ejection")
            assert cmes.status_code == 200
            assert cmes.json()["events"][0]["official_classification"] == "Not classified"

            # 4. Event detail
            ev_id = flares.json()["events"][0]["event_id"]
            detail = client.get(f"/api/events/{ev_id}")
            assert detail.status_code == 200
            assert detail.json()["explanation"]["information_type"] == "Explained"

            # 5. History preserves missing sensor gaps explicitly
            hist = client.get("/api/history?window=24h")
            assert hist.status_code == 200
            wind_series = hist.json()["solar_wind_speed_series"]
            assert any(pt["missing"] is True and pt["value"] is None for pt in wind_series)
            assert "gaps are shown explicitly" in hist.json()["data_coverage_note"]


def test_api_failure_and_stale_cache_fallback(tmp_path: Path):
    settings = _build_test_settings(tmp_path)
    # Seed expired cache in SQLite to verify stale warning behavior
    db = DatabaseManager(settings.resolved_db_path)
    db.set_cache(
        cache_key="noaa_alerts",
        source_name="NOAA SWPC (Official Alerts)",
        payload=[
            {
                "product_id": "OLD1",
                "issue_datetime": "2026-12-08T10:00:00Z",
                "message": "WARNING: Geomagnetic K-index of 5 expected",
            }
        ],
        ttl_seconds=-10,  # Already expired!
        latest_observation_time="2026-12-08T10:00:00Z",
    )

    app = create_app(settings)
    with respx.mock(assert_all_called=False) as respx_mock:
        respx_mock.get("https://services.swpc.noaa.gov/products/alerts.json").mock(
            return_value=httpx.Response(503)
        )
        with TestClient(app) as client:
            resp = client.get("/api/alerts")
            assert resp.status_code == 200
            body = resp.json()
            assert body["data_freshness"] == "stale"
            assert body["stale_warning"] is not None
            assert len(body["alerts"]) == 1
            assert body["alerts"][0]["product_id"] == "OLD1"

            # Uncached upstream failure returns unavailable without fabricated alerts
            respx_mock.get("https://services.swpc.noaa.gov/products/noaa-scales.json").mock(
                return_value=httpx.Response(500)
            )
            scales = client.get("/api/scales")
            assert scales.status_code == 200
            assert scales.json()["data_freshness"] == "unavailable"
            assert all(s["code"] == "Not classified" for s in scales.json()["current_scales"])


def test_noaa_goes_flares_fallback_when_donki_flr_404(tmp_path: Path):
    settings = _build_test_settings(tmp_path)
    app = create_app(settings)

    with respx.mock(assert_all_called=False) as respx_mock:
        _mock_all_upstream(respx_mock)
        # Override DONKI FLR to 404 (matching live NASA DONKI empty-flare 404 behavior)
        respx_mock.get("https://api.nasa.gov/DONKI/FLR").mock(
            return_value=httpx.Response(404)
        )
        with TestClient(app) as client:
            overview = client.get("/api/overview")
            assert overview.status_code == 200
            body = overview.json()
            assert body["data_freshness"] == "live"
            assert body["stale_warning"] is None

            flares = client.get("/api/events?category=Solar%20Flare")
            assert flares.status_code == 200
            assert flares.json()["data_freshness"] in ("live", "cached_fresh")
            assert flares.json()["stale_warning"] is None
            assert flares.json()["total_count"] == 1
            assert flares.json()["events"][0]["official_classification"] == "C2.4"
            assert "NOAA SWPC" in flares.json()["events"][0]["source"]
