"""Technology Impact Mapping Engine across 5 infrastructure sectors.

Engineering rules enforced:
- Never assumes every event affects every listed technology.
- Distinguishes possible impacts from confirmed impacts.
- Never claims an outage will occur or invents impact probabilities.
- Explains uncertainty and geographic/operational dependencies.
"""

from typing import List, Optional

from app.models.schemas import TechnologyImpactItem


def _item(
    sector: str,
    relevance: str,
    summary: str,
    uncertainty_note: str,
) -> TechnologyImpactItem:
    return TechnologyImpactItem(
        sector=sector,  # type: ignore[arg-type]
        relevance=relevance,  # type: ignore[arg-type]
        summary=summary,
        uncertainty_note=uncertainty_note,
    )


def map_geomagnetic_impacts(g_level: Optional[int]) -> List[TechnologyImpactItem]:
    """Map NOAA G-scale (0-5) to potential infrastructure effects."""
    if g_level is None:
        return map_unclassified_impacts(
            "Geomagnetic activity level is not officially classified."
        )

    if g_level == 0:
        return [
            _item(
                "GPS & GNSS Systems",
                "None expected",
                "Quiet geomagnetic conditions do not typically cause ionospheric disturbances affecting GNSS positioning.",
                "Localized atmospheric or local receiver effects are unrelated to geomagnetic storms.",
            ),
            _item(
                "High-Frequency Radio Communication",
                "None expected",
                "High-latitude and mid-latitude HF propagation is not disrupted by geomagnetic storm activity.",
                "Normal ionospheric variability still depends on solar illumination and frequency choice.",
            ),
            _item(
                "Satellite Operations",
                "None expected",
                "Nominal thermospheric drag and spacecraft surface-charging environment.",
                "Routine orbital operations remain within standard conditions.",
            ),
            _item(
                "Power Infrastructure",
                "None expected",
                "Geomagnetically induced currents (GICs) are not elevated.",
                "Below NOAA G1 threshold (Kp < 5).",
            ),
            _item(
                "Aviation & Polar Routes",
                "None expected",
                "No geomagnetic storm impact expected on aviation communications or navigation.",
                "Standard flight communication procedures apply.",
            ),
        ]

    if g_level == 1:
        return [
            _item(
                "GPS & GNSS Systems",
                "None expected",
                "Significant GNSS positioning disruptions are generally not expected at G1.",
                "Minor high-latitude scintillation is possible in isolated cases.",
            ),
            _item(
                "High-Frequency Radio Communication",
                "Possible minor effects",
                "Minor HF radio propagation fluctuations may occur at high latitudes.",
                "Mid- and low-latitude HF links are typically unaffected.",
            ),
            _item(
                "Satellite Operations",
                "Possible minor effects",
                "Minor impacts on satellite operations (slight surface charging or drag changes) are possible.",
                "Effects depend on spacecraft orbit altitude and shielding.",
            ),
            _item(
                "Power Infrastructure",
                "Possible minor effects",
                "Weak power grid fluctuations can occur, primarily in high-latitude networks.",
                "Actual grid response depends on ground conductivity and grid topology; outages are not expected.",
            ),
            _item(
                "Aviation & Polar Routes",
                "None expected",
                "Routine operations are normally unaffected unless paired with a separate R- or S-scale event.",
                "Polar HF communications remain subject to normal high-latitude ionospheric conditions.",
            ),
        ]

    if g_level == 2:
        return [
            _item(
                "GPS & GNSS Systems",
                "Possible minor effects",
                "High-latitude GNSS signals may experience minor ionospheric scintillation or brief accuracy degradation.",
                "Effects depend on receiver dual-frequency capability and local ionospheric structure.",
            ),
            _item(
                "High-Frequency Radio Communication",
                "Possible moderate effects",
                "HF radio propagation can fade at higher latitudes.",
                "Lower latitudes are usually less affected.",
            ),
            _item(
                "Satellite Operations",
                "Possible moderate effects",
                "Corrective actions to orientation may be required by ground teams; increased atmospheric drag may alter low-Earth orbit predictions.",
                "Impact varies by satellite orbit altitude and solar array orientation.",
            ),
            _item(
                "Power Infrastructure",
                "Possible moderate effects",
                "High-latitude power systems may experience voltage alarms; long-duration G2 storms can cause transformer damage in susceptible locations.",
                "Whether effects occur depends on storm duration, rate of magnetic change (dB/dt), and grid design.",
            ),
            _item(
                "Aviation & Polar Routes",
                "Possible minor effects",
                "High-latitude flights may experience intermittent HF radio fading.",
                "Satellite communications (SATCOM) and VHF at lower latitudes remain available.",
            ),
        ]

    if g_level == 3:
        return [
            _item(
                "GPS & GNSS Systems",
                "Possible moderate effects",
                "Intermittent satellite navigation and low-frequency radio navigation problems may occur.",
                "Actual degradation varies with latitude, ionospheric electron density, and multi-constellation use.",
            ),
            _item(
                "High-Frequency Radio Communication",
                "Possible moderate effects",
                "HF radio may be intermittent, especially at mid-to-high latitudes.",
                "Propagation depends on frequency band, solar zenith angle, and auroral oval expansion.",
            ),
            _item(
                "Satellite Operations",
                "Possible moderate effects",
                "Surface charging may occur on satellite components; increased drag on low-Earth-orbit satellites and orientation corrections may be needed.",
                "Operators monitor telemetry actively; outcomes depend on spacecraft hardening.",
            ),
            _item(
                "Power Infrastructure",
                "Possible moderate effects",
                "Voltage corrections may be required, and false alarms may trigger on some protection devices.",
                "Not every grid experiences effects; susceptibility depends on latitude, geology, and transformer grounding.",
            ),
            _item(
                "Aviation & Polar Routes",
                "Possible moderate effects",
                "Polar and high-latitude routes may face intermittent HF communications and GNSS degradation.",
                "Airlines monitor NOAA/ICAO advisories and use alternative communication channels when needed.",
            ),
        ]

    # G4 or G5
    severity_label = (
        "Possible significant effects"
    )
    return [
        _item(
            "GPS & GNSS Systems",
            severity_label,
            "Satellite navigation may be degraded for hours, and low-frequency radio navigation can be disrupted.",
            "Severity depends strongly on local time, latitude, and storm phase.",
        ),
        _item(
            "High-Frequency Radio Communication",
            severity_label,
            "HF radio propagation may be sporadic or blacked out across high and mid-latitudes."
            + (" At G5, HF blackouts may persist in some regions." if g_level == 5 else ""),
            "Propagation recovery depends on ionospheric recovery timescales.",
        ),
        _item(
            "Satellite Operations",
            severity_label,
            "Surface charging and tracking problems are possible; satellites may require orientation corrections and experience heightened orbital drag.",
            "Modern operational mitigation reduces risk, though unmitigated anomalies remain possible.",
        ),
        _item(
            "Power Infrastructure",
            severity_label,
            "Possible widespread voltage control problems and protective system trips; grid operators may take preventive load/reactive-power actions.",
            "G4/G5 conditions increase risk of grid stress, but specific blackouts cannot be predicted from Kp alone.",
        ),
        _item(
            "Aviation & Polar Routes",
            severity_label,
            "Polar routes may experience HF communication disruptions and potential rerouting depending on concurrent radiation/communication advisories.",
            "Flight dispatchers rely on ICAO space weather centers for route-specific decisions.",
        ),
    ]


def map_radio_blackout_impacts(r_level: Optional[int]) -> List[TechnologyImpactItem]:
    """Map NOAA R-scale (0-5) solar flare X-ray impacts."""
    if r_level is None:
        return map_unclassified_impacts(
            "Solar X-ray event does not have an assigned NOAA R-scale classification."
        )
    if r_level == 0:
        return [
            _item(
                "GPS & GNSS Systems",
                "None expected",
                "X-ray flux is below the M1 (R1) threshold; GNSS signals are not expected to be affected.",
                "Routine atmospheric delays remain normal.",
            ),
            _item(
                "High-Frequency Radio Communication",
                "None expected",
                "Sunlit-side HF radio absorption from solar X-rays is within background levels.",
                "Normal propagation depends on ionospheric conditions.",
            ),
            _item(
                "Satellite Operations",
                "None expected",
                "Minor C/B/A flares do not cause R-scale operational disruptions.",
                "No special satellite mitigation typically required.",
            ),
            _item(
                "Power Infrastructure",
                "None expected",
                "Solar X-ray flares alone do not induce geomagnetically induced currents in power grids.",
                "Power grids respond to geomagnetic storms (G-scale), not X-ray radio blackouts.",
            ),
            _item(
                "Aviation & Polar Routes",
                "None expected",
                "No sunlit-side solar flare radio blackout expected at this flux level.",
                "Standard aviation communications apply.",
            ),
        ]

    relevance = (
        "Possible minor effects"
        if r_level == 1
        else "Possible moderate effects"
        if r_level in (2, 3)
        else "Possible significant effects"
    )
    duration_note = (
        "briefly (minutes)"
        if r_level == 1
        else "for tens of minutes to ~1 hour"
        if r_level in (2, 3)
        else "for one to several hours"
    )
    return [
        _item(
            "GPS & GNSS Systems",
            "Possible minor effects" if r_level <= 2 else "Possible moderate effects",
            "Low-frequency navigation signals and sunlit-side ionospheric phase measurements may experience temporary degradation.",
            "Occurs primarily on the sunlit hemisphere during peak flare emission.",
        ),
        _item(
            "High-Frequency Radio Communication",
            relevance,
            f"Degradation or blackout of HF radio communication on the sunlit side of Earth is possible {duration_note}.",
            "Only affects Earth's sunlit hemisphere and recovers once X-ray flux subsides.",
        ),
        _item(
            "Satellite Operations",
            "None expected" if r_level <= 2 else "Possible minor effects",
            "Direct X-ray bursts can slightly heat the upper atmosphere; major satellite impacts depend on whether a CME or S-scale particle event accompanies the flare.",
            "Flare X-rays alone do not cause geomagnetic storms.",
        ),
        _item(
            "Power Infrastructure",
            "None expected",
            "Power grids are not directly affected by solar X-ray radio blackouts.",
            "Grid impacts only become relevant if an associated CME triggers a geomagnetic storm days later.",
        ),
        _item(
            "Aviation & Polar Routes",
            "Possible minor effects" if r_level <= 2 else "Possible moderate effects",
            "Flights operating on the sunlit side of Earth relying on HF radio may experience temporary signal fadeouts.",
            "SATCOM and VHF line-of-sight links remain unaffected by D-layer X-ray absorption.",
        ),
    ]


def map_radiation_storm_impacts(s_level: Optional[int]) -> List[TechnologyImpactItem]:
    """Map NOAA S-scale (0-5) solar radiation storms."""
    if s_level is None or s_level == 0:
        return map_geomagnetic_impacts(0)

    relevance = (
        "Possible minor effects"
        if s_level == 1
        else "Possible moderate effects"
        if s_level in (2, 3)
        else "Possible significant effects"
    )
    return [
        _item(
            "GPS & GNSS Systems",
            "None expected" if s_level <= 2 else "Possible minor effects",
            "Energetic protons primarily affect polar ionospheric absorption rather than mid-latitude GNSS.",
            "GNSS availability remains normal across most populated latitudes.",
        ),
        _item(
            "High-Frequency Radio Communication",
            relevance,
            "Polar Cap Absorption (PCA) can degrade or black out HF radio communications through polar regions.",
            "Restricted primarily to high geomagnetic latitudes (polar cap).",
        ),
        _item(
            "Satellite Operations",
            "Possible minor effects" if s_level <= 2 else "Possible moderate effects",
            "Elevated energetic proton flux can cause single-event upsets in spacecraft electronics or noise in star-tracker/imaging sensors.",
            "Severity depends on orbit inclination, shielding, and duration.",
        ),
        _item(
            "Power Infrastructure",
            "None expected",
            "Solar radiation storms do not directly drive ground-level geomagnetically induced currents.",
            "Power grids are governed by G-scale geomagnetic variations.",
        ),
        _item(
            "Aviation & Polar Routes",
            relevance,
            "Elevated radiation levels at high altitudes near the poles and polar HF radio degradation may prompt route/altitude adjustments.",
            "Airlines follow official NOAA/ICAO radiation advisories for polar operations.",
        ),
    ]


def map_unclassified_impacts(reason: str) -> List[TechnologyImpactItem]:
    """Return neutral impact entries for events without an official NOAA scale (e.g. CME, HSS, IPS)."""
    return [
        _item(
            sector,
            "Not applicable / Unclassified",
            reason,
            "Technological impact depends on whether this solar/interplanetary event reaches Earth with strong southward magnetic field (Bz) and triggers an official NOAA G-, R-, or S-scale condition.",
        )
        for sector in (
            "GPS & GNSS Systems",
            "High-Frequency Radio Communication",
            "Satellite Operations",
            "Power Infrastructure",
            "Aviation & Polar Routes",
        )
    ]
