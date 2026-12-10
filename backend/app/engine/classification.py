"""Event Classification & Normalization Engine for NASA DONKI and NOAA SWPC."""

from typing import Any, Dict, List, Optional

from app.db.database import normalize_utc_iso
from app.engine.explainer import (
    explain_cme_event,
    explain_geomagnetic_condition,
    explain_noaa_alert,
    explain_solar_flare,
    explain_solar_wind_event,
)
from app.engine.severity import kp_to_g_scale, parse_noaa_alert_scale
from app.models.schemas import NOAAAlertItem, SpaceWeatherEvent


def _extract_cme_metrics(cme: Dict[str, Any]) -> Dict[str, Any]:
    analyses = cme.get("cmeAnalyses")
    if not isinstance(analyses, list) or not analyses:
        return {}
    chosen = next(
        (a for a in analyses if isinstance(a, dict) and a.get("isMostAccurate")),
        analyses[0] if isinstance(analyses[0], dict) else None,
    )
    if not isinstance(chosen, dict):
        return {}
    return {
        "speed_kms": chosen.get("speed"),
        "half_angle_deg": chosen.get("halfAngle"),
        "type": chosen.get("type"),
        "latitude": chosen.get("latitude"),
        "longitude": chosen.get("longitude"),
    }


def normalize_donki_events(
    donki_data: Dict[str, List[Dict[str, Any]]], retrieved_at: str
) -> List[SpaceWeatherEvent]:
    """Convert raw NASA DONKI payloads into validated SpaceWeatherEvent records."""
    events: List[SpaceWeatherEvent] = []
    source_name = "NASA DONKI"

    # 1. Solar Flares (FLR)
    for item in donki_data.get("FLR", []):
        if not isinstance(item, dict):
            continue
        flr_id = str(item.get("flrID") or "").strip()
        if not flr_id:
            continue
        class_type = str(item.get("classType") or "").strip() or "Not classified"
        source_loc = item.get("sourceLocation")
        active_region = item.get("activeRegionNum")
        begin_t = normalize_utc_iso(item.get("beginTime"))
        peak_t = normalize_utc_iso(item.get("peakTime"))
        end_t = normalize_utc_iso(item.get("endTime"))
        note = str(item.get("note") or "").strip()
        link = item.get("link")

        desc = (
            note
            or f"GOES {class_type} solar flare observed"
            + (f" at {source_loc}" if source_loc else "")
            + (f" (Active Region {active_region})" if active_region else "")
            + "."
        )
        events.append(
            SpaceWeatherEvent(
                event_id=f"donki-{flr_id}",
                name=f"Solar Flare ({class_type})" if class_type != "Not classified" else "Solar Flare",
                category="Solar Flare",
                start_time=begin_t or peak_t,
                end_time=end_t,
                peak_time=peak_t,
                retrieved_at=retrieved_at,
                source=source_name,
                source_url=link,
                official_classification=class_type,
                information_type="Observed",
                description=desc,
                raw_metrics={
                    "classType": class_type,
                    "sourceLocation": source_loc,
                    "activeRegionNum": active_region,
                },
                explanation=explain_solar_flare(
                    class_type=None if class_type == "Not classified" else class_type,
                    source_location=source_loc,
                    source_reference=f"NASA DONKI FLR ({flr_id})",
                ),
            )
        )

    # 2. Coronal Mass Ejections (CME)
    for item in donki_data.get("CME", []):
        if not isinstance(item, dict):
            continue
        cme_id = str(item.get("activityID") or "").strip()
        if not cme_id:
            continue
        start_t = normalize_utc_iso(item.get("startTime"))
        metrics = _extract_cme_metrics(item)
        speed = metrics.get("speed_kms")
        half_angle = metrics.get("half_angle_deg")
        cme_type = metrics.get("type")
        note = str(item.get("note") or "").strip()
        desc = (
            note
            or f"Coronal Mass Ejection detected{f' with speed {speed} km/s' if speed else ''}."
        )
        events.append(
            SpaceWeatherEvent(
                event_id=f"donki-{cme_id}",
                name=(
                    f"Coronal Mass Ejection ({int(speed)} km/s)"
                    if isinstance(speed, (int, float))
                    else "Coronal Mass Ejection"
                ),
                category="Coronal Mass Ejection",
                start_time=start_t,
                end_time=None,
                peak_time=start_t,
                retrieved_at=retrieved_at,
                source=source_name,
                source_url=item.get("link"),
                official_classification="Not classified",
                information_type="Observed",
                description=desc,
                raw_metrics={
                    **metrics,
                    "sourceLocation": item.get("sourceLocation"),
                    "activeRegionNum": item.get("activeRegionNum"),
                },
                explanation=explain_cme_event(
                    speed_kms=float(speed) if isinstance(speed, (int, float)) else None,
                    half_angle=float(half_angle) if isinstance(half_angle, (int, float)) else None,
                    cme_type=cme_type,
                    source_reference=f"NASA DONKI CME ({cme_id})",
                ),
            )
        )

    # 3. Geomagnetic Storms (GST)
    for item in donki_data.get("GST", []):
        if not isinstance(item, dict):
            continue
        gst_id = str(item.get("gstID") or "").strip()
        if not gst_id:
            continue
        start_t = normalize_utc_iso(item.get("startTime"))
        kp_entries = item.get("allKpIndex") or []
        kp_values = [
            float(e["kpIndex"])
            for e in kp_entries
            if isinstance(e, dict) and isinstance(e.get("kpIndex"), (int, float))
        ]
        max_kp = max(kp_values) if kp_values else None
        g_lvl = kp_to_g_scale(max_kp)
        classification = f"G{g_lvl}" if g_lvl and g_lvl >= 1 else "Not classified"
        events.append(
            SpaceWeatherEvent(
                event_id=f"donki-{gst_id}",
                name=(
                    f"Geomagnetic Storm ({classification}, Kp {max_kp:.1f})"
                    if max_kp is not None and classification != "Not classified"
                    else "Geomagnetic Storm"
                ),
                category="Geomagnetic Storm",
                start_time=start_t,
                end_time=None,
                peak_time=start_t,
                retrieved_at=retrieved_at,
                source=source_name,
                source_url=item.get("link"),
                official_classification=classification,
                information_type="Observed",
                description=(
                    f"Geomagnetic storm recorded with peak Kp {max_kp:.2f}."
                    if max_kp is not None
                    else "Geomagnetic storm recorded in NASA DONKI."
                ),
                raw_metrics={"maxKp": max_kp, "kpSeriesCount": len(kp_entries)},
                explanation=explain_geomagnetic_condition(
                    g_level=g_lvl,
                    kp_value=max_kp,
                    observed_or_forecast="Observed",
                    source_reference=f"NASA DONKI GST ({gst_id})",
                ),
            )
        )

    # 4. Interplanetary Shocks (IPS)
    for item in donki_data.get("IPS", []):
        if not isinstance(item, dict):
            continue
        ips_id = str(item.get("activityID") or "").strip()
        if not ips_id:
            continue
        ev_t = normalize_utc_iso(item.get("eventTime"))
        loc = item.get("location")
        events.append(
            SpaceWeatherEvent(
                event_id=f"donki-{ips_id}",
                name=f"Interplanetary Shock{f' ({loc})' if loc else ''}",
                category="Solar Wind Event",
                start_time=ev_t,
                end_time=None,
                peak_time=ev_t,
                retrieved_at=retrieved_at,
                source=source_name,
                source_url=item.get("link"),
                official_classification="Not classified",
                information_type="Observed",
                description=f"Interplanetary shock observed{f' near {loc}' if loc else ''}.",
                raw_metrics={"location": loc, "subtype": "Interplanetary Shock"},
                explanation=explain_solar_wind_event(
                    event_kind="IPS",
                    location=loc,
                    source_reference=f"NASA DONKI IPS ({ips_id})",
                ),
            )
        )

    # 5. High-Speed Streams (HSS)
    for item in donki_data.get("HSS", []):
        if not isinstance(item, dict):
            continue
        hss_id = str(item.get("hssID") or "").strip()
        if not hss_id:
            continue
        ev_t = normalize_utc_iso(item.get("eventTime"))
        events.append(
            SpaceWeatherEvent(
                event_id=f"donki-{hss_id}",
                name="Solar Wind High-Speed Stream",
                category="Solar Wind Event",
                start_time=ev_t,
                end_time=None,
                peak_time=ev_t,
                retrieved_at=retrieved_at,
                source=source_name,
                source_url=item.get("link"),
                official_classification="Not classified",
                information_type="Observed",
                description="High-speed solar wind stream observed by spacecraft instruments.",
                raw_metrics={"subtype": "High-Speed Stream"},
                explanation=explain_solar_wind_event(
                    event_kind="HSS",
                    location=None,
                    source_reference=f"NASA DONKI HSS ({hss_id})",
                ),
            )
        )

    events.sort(key=lambda e: e.start_time or "", reverse=True)
    return events


def normalize_noaa_flares(
    raw_flares: List[Dict[str, Any]], retrieved_at: str
) -> List[SpaceWeatherEvent]:
    """Convert NOAA SWPC GOES X-ray flare events into validated SpaceWeatherEvent records."""
    events: List[SpaceWeatherEvent] = []
    source_name = "NOAA SWPC (GOES Primary)"
    for item in raw_flares:
        begin_t = item.get("begin_time")
        max_t = item.get("max_time")
        end_t = item.get("end_time")
        max_class = str(item.get("max_class") or "").strip() or "Not classified"
        sat = item.get("satellite")
        event_id = f"noaa-flr-{begin_t or max_t}-{max_class}"
        desc = (
            f"GOES{f'-{sat}' if sat else ''} detected a {max_class} solar X-ray flare "
            f"(0.1–0.8 nm)."
        )
        events.append(
            SpaceWeatherEvent(
                event_id=event_id,
                name=(
                    f"Solar Flare ({max_class})"
                    if max_class != "Not classified"
                    else "Solar Flare"
                ),
                category="Solar Flare",
                start_time=begin_t or max_t,
                end_time=end_t,
                peak_time=max_t,
                retrieved_at=retrieved_at,
                source=source_name,
                source_url="https://www.swpc.noaa.gov/products/goes-x-ray-flux",
                official_classification=max_class,
                information_type="Observed",
                description=desc,
                raw_metrics={
                    "classType": max_class,
                    "satellite": sat,
                    "maxXrlong": item.get("max_xrlong"),
                },
                explanation=explain_solar_flare(
                    class_type=None if max_class == "Not classified" else max_class,
                    source_location=None,
                    source_reference=f"NOAA SWPC GOES{f'-{sat}' if sat else ''} X-Ray Flare",
                ),
            )
        )
    events.sort(key=lambda e: e.start_time or "", reverse=True)
    return events


def normalize_noaa_alerts(
    raw_alerts: List[Dict[str, Any]], retrieved_at: str
) -> List[NOAAAlertItem]:
    items: List[NOAAAlertItem] = []
    for idx, raw in enumerate(raw_alerts):
        product_id = raw.get("product_id", "UNKNOWN")
        issue_dt = normalize_utc_iso(raw.get("issue_datetime"))
        message = raw.get("message", "")
        scale_code, info_type = parse_noaa_alert_scale(message)
        alert_id = f"noaa-{product_id}-{issue_dt or idx}"
        items.append(
            NOAAAlertItem(
                alert_id=alert_id,
                product_id=product_id,
                issue_datetime=issue_dt,
                retrieved_at=retrieved_at,
                message=message,
                parsed_scale=scale_code,
                information_type=info_type,  # type: ignore[arg-type]
                explanation=explain_noaa_alert(
                    scale_code=scale_code,
                    observed_or_forecast=info_type,  # type: ignore[arg-type]
                    message=message,
                    source_reference=f"NOAA SWPC Alert ({product_id})",
                ),
            )
        )
    return items
