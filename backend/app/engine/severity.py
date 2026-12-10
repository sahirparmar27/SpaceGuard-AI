"""Official NOAA Space Weather Scale and threshold interpretation."""

import re
from typing import Dict, List, Optional, Tuple

from app.models.schemas import DashboardStatusLevel, NOAAScaleInfo

NOAA_G_SCALE: Dict[int, Tuple[str, str]] = {
    0: ("None", "Geomagnetic activity is below storm thresholds (Kp < 5)."),
    1: ("Minor", "Kp = 5. Weak power grid fluctuations possible; minor impact on satellite operations; aurora visible at high latitudes."),
    2: ("Moderate", "Kp = 6. High-latitude power systems may experience voltage alarms; spacecraft drag increases; HF radio propagation can fade at higher latitudes."),
    3: ("Strong", "Kp = 7. Voltage corrections may be required on some power systems; surface charging and drag on satellites; intermittent satellite navigation and LF/HF radio issues."),
    4: ("Severe", "Kp = 8 to 9-. Possible widespread voltage control problems in power systems; satellite surface charging and tracking issues; degraded satellite navigation for hours."),
    5: ("Extreme", "Kp = 9. Widespread power grid voltage control and protective system problems possible; extensive satellite orientation/charging issues; HF radio blackout possible for days in some regions."),
}

NOAA_R_SCALE: Dict[int, Tuple[str, str]] = {
    0: ("None", "Solar X-ray flux is below the M1 (R1) radio blackout threshold."),
    1: ("Minor", "M1–M4 class flare. Weak or minor degradation of HF radio communication on the sunlit side of Earth; occasional loss of radio contact."),
    2: ("Moderate", "M5–M9 class flare. Limited blackout of HF radio communication on the sunlit side (loss of radio contact for tens of minutes); degradation of low-frequency navigation signals."),
    3: ("Strong", "X1–X9 class flare. Wide-area blackout of HF radio communication and loss of radio contact for about an hour on the sunlit side of Earth."),
    4: ("Severe", "X10–X19 class flare. HF radio blackout on most of the sunlit side of Earth for one to two hours; low-frequency navigation outages."),
    5: ("Extreme", "X20+ class flare. Complete HF radio blackout on the entire sunlit side of Earth lasting for a number of hours."),
}

NOAA_S_SCALE: Dict[int, Tuple[str, str]] = {
    0: ("None", "Solar energetic proton flux is below the S1 (10 MeV ≥ 10 pfu) radiation storm threshold."),
    1: ("Minor", "Minor impacts on HF radio in polar regions."),
    2: ("Moderate", "Small effects on HF radio through polar regions; elevated radiation exposure at high altitudes; infrequent single-event upsets in satellites."),
    3: ("Strong", "Radiation hazard avoidance recommended for astronauts on EVA; passengers/crew in high-latitude flights may experience elevated radiation; polar HF radio blackouts."),
    4: ("Severe", "Unavoidable high radiation hazard to astronauts on EVA; memory/imaging noise on satellites; blackout of HF radio communications through polar regions."),
    5: ("Extreme", "Extreme radiation hazard for astronauts and high-latitude flights; satellites may be rendered useless or suffer severe memory/solar-panel degradation; complete polar HF blackout."),
}

_SCALE_RE = re.compile(r"\b([GRS])([1-5])\b")
_FLARE_CLASS_RE = re.compile(r"\b([ABCMX])(\d+(?:\.\d+)?)\b", re.IGNORECASE)


def flare_class_to_r_scale(class_type: Optional[str]) -> Optional[int]:
    """Map an official GOES X-ray flare class (e.g. M5.2, X1.4) to NOAA R-scale (0-5)."""
    if not class_type:
        return None
    match = _FLARE_CLASS_RE.search(class_type.strip())
    if not match:
        return None
    letter = match.group(1).upper()
    magnitude = float(match.group(2))
    if letter in ("A", "B", "C"):
        return 0
    if letter == "M":
        return 2 if magnitude >= 5.0 else 1
    if letter == "X":
        if magnitude >= 20.0:
            return 5
        if magnitude >= 10.0:
            return 4
        return 3
    return None


def kp_to_g_scale(kp: Optional[float]) -> Optional[int]:
    """Map observed/reported Kp index to NOAA G-scale (0-5)."""
    if kp is None:
        return None
    if kp >= 9.0:
        return 5
    if kp >= 8.0:
        return 4
    if kp >= 7.0:
        return 3
    if kp >= 6.0:
        return 2
    if kp >= 5.0:
        return 1
    return 0


def xray_flux_to_flare_class(flux: Optional[float]) -> Optional[str]:
    """Convert GOES 0.1-0.8 nm X-ray flux (W/m^2) into GOES class string (e.g. C2.4)."""
    if flux is None or flux <= 0:
        return None
    if flux >= 1e-4:
        return f"X{flux / 1e-4:.1f}"
    if flux >= 1e-5:
        return f"M{flux / 1e-5:.1f}"
    if flux >= 1e-6:
        return f"C{flux / 1e-6:.1f}"
    if flux >= 1e-7:
        return f"B{flux / 1e-7:.1f}"
    return f"A{flux / 1e-8:.1f}"


def compute_simplified_dashboard_status(
    kp: Optional[float],
    g_level: Optional[int],
    r_level: Optional[int],
    s_level: Optional[int],
    wind_speed: Optional[float],
) -> Tuple[DashboardStatusLevel, str]:
    """Compute a simplified overview label (never a replacement for official NOAA scales)."""
    if kp is None and g_level is None and r_level is None and wind_speed is None:
        return (
            "Unavailable",
            "Live space-weather telemetry is currently unavailable from upstream feeds.",
        )

    max_scale = max(
        [lvl for lvl in (g_level, r_level, s_level) if lvl is not None], default=0
    )
    if max_scale >= 1 or (kp is not None and kp >= 5.0):
        return (
            "Storm conditions",
            "Official NOAA storm or blackout thresholds (G1+, R1+, or S1+ / Kp >= 5) are active or recently reported.",
        )
    if (kp is not None and kp >= 4.0) or (wind_speed is not None and wind_speed >= 550.0):
        return (
            "Active",
            "Geomagnetic activity or solar wind speed is elevated above typical background levels, though below NOAA G1 storm threshold.",
        )
    if (kp is not None and kp >= 3.0) or (wind_speed is not None and wind_speed >= 450.0):
        return (
            "Unsettled",
            "Mildly elevated solar wind or geomagnetic fluctuations are present without storm-level conditions.",
        )
    return (
        "Quiet",
        "Measured geomagnetic and solar X-ray conditions are within quiet background levels.",
    )


def parse_noaa_alert_scale(message: str) -> Tuple[str, str]:
    """Extract official G/R/S scale and whether an alert is Observed vs Forecast."""
    upper = message.upper()
    matches = _SCALE_RE.findall(upper)
    if matches:
        # Pick highest level if multiple scales appear
        letter, level_str = max(matches, key=lambda m: int(m[1]))
        scale_code = f"{letter}{level_str}"
    else:
        scale_code = "Not classified"

    if any(word in upper for word in ("WATCH:", "WATCH ", "OUTLOOK", "FORECAST")):
        info_type = "Forecast"
    else:
        info_type = "Observed"

    return scale_code, info_type


def build_noaa_scales_list(
    raw_scales: dict, observed_time: Optional[str]
) -> List[NOAAScaleInfo]:
    """Build structured G, R, S scale objects from NOAA's noaa-scales.json."""
    current = raw_scales.get("0") if isinstance(raw_scales, dict) else None
    results: List[NOAAScaleInfo] = []

    specs = [
        ("G", NOAA_G_SCALE, "Geomagnetic Storm"),
        ("R", NOAA_R_SCALE, "Radio Blackout"),
        ("S", NOAA_S_SCALE, "Solar Radiation Storm"),
    ]

    for scale_letter, table, _title in specs:
        level: Optional[int] = None
        if isinstance(current, dict) and isinstance(current.get(scale_letter), dict):
            raw_lvl = current[scale_letter].get("Scale")
            try:
                level = int(raw_lvl)
            except (TypeError, ValueError):
                level = None

        if level is not None and level in table:
            label, desc = table[level]
            code = f"{scale_letter}{level}"
        else:
            label = "Not classified"
            desc = "Official scale status unavailable from NOAA SWPC."
            code = "Not classified"

        results.append(
            NOAAScaleInfo(
                scale_type=scale_letter,  # type: ignore[arg-type]
                level=level,
                code=code,
                label=label,
                official_description=desc,
                observed_or_forecast="Observed",
                timestamp=observed_time,
                source="NOAA Space Weather Prediction Center (SWPC)",
            )
        )
    return results


def get_scale_reference_tables() -> Dict[str, List[Dict[str, str]]]:
    """Return official NOAA G, R, and S scale definitions (levels 1-5)."""
    return {
        "G": [
            {"code": f"G{k}", "label": v[0], "description": v[1]}
            for k, v in NOAA_G_SCALE.items()
            if k >= 1
        ],
        "R": [
            {"code": f"R{k}", "label": v[0], "description": v[1]}
            for k, v in NOAA_R_SCALE.items()
            if k >= 1
        ],
        "S": [
            {"code": f"S{k}", "label": v[0], "description": v[1]}
            for k, v in NOAA_S_SCALE.items()
            if k >= 1
        ],
    }
