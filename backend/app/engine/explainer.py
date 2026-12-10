"""Plain Language Explanation Engine with transparent evidence provenance."""

from typing import List, Literal, Optional

from app.engine.impact_mapping import (
    map_geomagnetic_impacts,
    map_radiation_storm_impacts,
    map_radio_blackout_impacts,
    map_unclassified_impacts,
)
from app.engine.severity import (
    NOAA_G_SCALE,
    NOAA_R_SCALE,
    NOAA_S_SCALE,
    flare_class_to_r_scale,
    kp_to_g_scale,
)
from app.models.schemas import SpaceWeatherExplanation, TechnologyImpactItem


def explain_geomagnetic_condition(
    *,
    g_level: Optional[int],
    kp_value: Optional[float],
    observed_or_forecast: Literal["Observed", "Forecast", "Mixed"],
    source_reference: str,
) -> SpaceWeatherExplanation:
    if g_level is None and kp_value is not None:
        g_level = kp_to_g_scale(kp_value)

    if g_level is None:
        return SpaceWeatherExplanation(
            official_classification="Not classified",
            observed_or_forecast=observed_or_forecast,
            technical_explanation="Geomagnetic storm level is not currently available from an official source.",
            simple_explanation="We do not currently have an official geomagnetic storm level to interpret.",
            potential_technology_impacts=map_unclassified_impacts(
                "Official geomagnetic classification is currently unavailable."
            ),
            confidence_and_limitations="No official NOAA G-scale or Kp measurement was available at retrieval time.",
            source_reference=source_reference,
        )

    label, official_desc = NOAA_G_SCALE.get(g_level, ("Not classified", ""))
    classification = f"G{g_level} ({label})" if g_level >= 1 else "G0 (Quiet / Below Storm Threshold)"

    if g_level == 0:
        simple = (
            f"Earth's magnetic field is currently quiet (Kp {kp_value:.1f} — below storm thresholds). "
            if kp_value is not None
            else "Earth's magnetic field is currently quiet (below G1 storm threshold). "
        ) + "Ordinary users and everyday technologies are not expected to experience space-weather disruptions."
    elif g_level == 1:
        simple = (
            "An official G1 (Minor) geomagnetic storm level has been reported. "
            "Weak power-system fluctuations and minor impacts on satellites or high-latitude radio are possible, "
            "while aurora may become visible at high latitudes. Most people on the ground will notice no disruption."
        )
    elif g_level == 2:
        simple = (
            "An official G2 (Moderate) geomagnetic storm level has been reported. "
            "High-latitude power systems and satellite operators may need routine monitoring, and high-frequency radio can fade near polar regions. "
            "Everyday consumer devices generally continue operating normally."
        )
    elif g_level == 3:
        simple = (
            "An official G3 (Strong) geomagnetic storm level has been reported. "
            "At this level, some high-frequency radio communication disruptions and satellite navigation inaccuracies are possible. "
            "Certain satellite operations and power-system operations may also require additional attention. "
            "Actual effects depend on location, duration, infrastructure, and other conditions."
        )
    else:
        simple = (
            f"An official {classification} geomagnetic storm level has been reported. "
            "At severe-to-extreme levels, satellite navigation degradation, high-frequency radio blackouts, satellite surface charging, "
            "and increased electrical grid management challenges are possible—especially at higher latitudes. "
            "Whether specific disruptions occur depends on storm duration, orientation, and grid resilience."
        )

    return SpaceWeatherExplanation(
        official_classification=classification,
        observed_or_forecast=observed_or_forecast,
        technical_explanation=official_desc
        + (f" Latest planetary Kp: {kp_value:.2f}." if kp_value is not None else ""),
        simple_explanation=simple,
        potential_technology_impacts=map_geomagnetic_impacts(g_level),
        confidence_and_limitations=(
            "Based on official NOAA G-scale thresholds. Impacts listed represent documented possibilities, not guaranteed outages; "
            "actual effects depend strongly on geomagnetic latitude, local ground conductivity, storm duration, and operator mitigation."
        ),
        source_reference=source_reference,
    )


def explain_solar_flare(
    *,
    class_type: Optional[str],
    source_location: Optional[str],
    source_reference: str,
) -> SpaceWeatherExplanation:
    r_level = flare_class_to_r_scale(class_type)
    classification = class_type.strip().upper() if class_type else "Not classified"
    loc_phrase = f" from solar region {source_location}" if source_location else ""

    if r_level is None:
        return SpaceWeatherExplanation(
            official_classification="Not classified",
            observed_or_forecast="Observed",
            technical_explanation=f"Solar flare event recorded{loc_phrase} without a standard GOES X-ray class.",
            simple_explanation="A solar flare was recorded, but no official GOES X-ray strength class was attached to classify its radio-blackout potential.",
            potential_technology_impacts=map_unclassified_impacts(
                "No official GOES X-ray class or NOAA R-scale level was reported."
            ),
            confidence_and_limitations="Incomplete classification metadata prevents mapping to NOAA R-scale radio blackout thresholds.",
            source_reference=source_reference,
        )

    r_label, r_desc = NOAA_R_SCALE[r_level]
    if r_level == 0:
        official_label = f"{classification} (Below R1 threshold)"
        simple = (
            f"A {classification} solar flare occurred{loc_phrase}. "
            "Flares below M1 (R1) are routine solar activity and do not cause significant radio blackouts or technological disruptions on Earth."
        )
    else:
        official_label = f"{classification} / R{r_level} ({r_label})"
        simple = (
            f"A {classification} solar flare{loc_phrase} reached the official NOAA R{r_level} ({r_label}) radio blackout level. "
            "Solar flares travel at the speed of light and can briefly ionize Earth's upper atmosphere on the sunlit side, "
            "potentially degrading high-frequency radio signals. A flare alone does not cause a power outage or geomagnetic storm unless a coronal mass ejection also reaches Earth."
        )

    return SpaceWeatherExplanation(
        official_classification=official_label,
        observed_or_forecast="Observed",
        technical_explanation=f"GOES X-ray classification {classification}{loc_phrase}. {r_desc}",
        simple_explanation=simple,
        potential_technology_impacts=map_radio_blackout_impacts(r_level),
        confidence_and_limitations=(
            "Solar flare X-ray effects occur only on the sunlit side of Earth and end quickly after peak flux subsides. "
            "Whether a geomagnetic storm follows depends separately on whether a CME was launched toward Earth."
        ),
        source_reference=source_reference,
    )


def explain_cme_event(
    *,
    speed_kms: Optional[float],
    half_angle: Optional[float],
    cme_type: Optional[str],
    source_reference: str,
) -> SpaceWeatherExplanation:
    speed_text = f"~{speed_kms:.0f} km/s" if speed_kms is not None else "undetermined speed"
    angle_text = f"{half_angle:.0f}° half-angle" if half_angle is not None else "unknown angular width"
    type_text = f" (type {cme_type})" if cme_type else ""

    tech = (
        f"Coronal Mass Ejection observed with estimated radial speed {speed_text}, "
        f"{angle_text}{type_text}. CMEs do not carry an official NOAA G/R/S scale until arrival or modeled impact."
    )
    simple = (
        f"The Sun ejected a cloud of magnetized plasma into space at {speed_text}. "
        "By itself, a CME detection does not mean Earth will be hit or that a storm will happen. "
        "Scientists track its direction and speed to see if it may reach Earth's magnetic field 1 to 4 days later."
    )
    return SpaceWeatherExplanation(
        official_classification="Not classified",
        observed_or_forecast="Observed",
        technical_explanation=tech,
        simple_explanation=simple,
        potential_technology_impacts=map_unclassified_impacts(
            "A CME observation alone has no official NOAA storm scale until Earth-directed arrival and magnetic orientation are confirmed."
        ),
        confidence_and_limitations=(
            "Coronagraph imagery involves projection uncertainty, and a CME's geomagnetic impact depends heavily on whether its magnetic field (Bz) points southward upon arrival."
        ),
        source_reference=source_reference,
    )


def explain_solar_wind_event(
    *,
    event_kind: Literal["IPS", "HSS"],
    location: Optional[str],
    source_reference: str,
) -> SpaceWeatherExplanation:
    if event_kind == "IPS":
        tech = f"Interplanetary Shock detected{f' at {location}' if location else ''}. Shock passages mark sudden jumps in solar wind speed, density, and magnetic field."
        simple = (
            "Spacecraft sensors detected an interplanetary shock wave in the solar wind—often the leading edge of a fast plasma cloud. "
            "When a shock reaches Earth's magnetic field, it can compress the magnetosphere and sometimes precede geomagnetic activity."
        )
    else:
        tech = "Solar Wind High-Speed Stream (HSS) detected, typically originating from a solar coronal hole."
        simple = (
            "A fast-moving stream of solar wind particles from a cooler, open region of the Sun's corona is flowing through space. "
            "High-speed streams frequently cause unsettled to minor geomagnetic activity and high-latitude aurora without extreme disruptions."
        )

    return SpaceWeatherExplanation(
        official_classification="Not classified",
        observed_or_forecast="Observed",
        technical_explanation=tech,
        simple_explanation=simple,
        potential_technology_impacts=map_unclassified_impacts(
            "Solar wind shock/stream detections are not assigned an official NOAA G/R/S scale unless geomagnetic thresholds are crossed."
        ),
        confidence_and_limitations=(
            "Upstream solar wind detections at L1 or other spacecraft provide ~15–60 minutes of lead time at Earth, "
            "and geomagnetic impact depends strongly on magnetic field orientation (Bz)."
        ),
        source_reference=source_reference,
    )


def explain_noaa_alert(
    *,
    scale_code: str,
    observed_or_forecast: Literal["Observed", "Forecast"],
    message: str,
    source_reference: str,
) -> SpaceWeatherExplanation:
    if scale_code.startswith("G") and len(scale_code) == 2 and scale_code[1].isdigit():
        return explain_geomagnetic_condition(
            g_level=int(scale_code[1]),
            kp_value=None,
            observed_or_forecast=observed_or_forecast,
            source_reference=source_reference,
        )

    if scale_code.startswith("R") and len(scale_code) == 2 and scale_code[1].isdigit():
        r_lvl = int(scale_code[1])
        r_label, r_desc = NOAA_R_SCALE[r_lvl]
        mode_word = "forecast/watch" if observed_or_forecast == "Forecast" else "observed alert"
        return SpaceWeatherExplanation(
            official_classification=f"{scale_code} ({r_label})",
            observed_or_forecast=observed_or_forecast,
            technical_explanation=r_desc,
            simple_explanation=(
                f"NOAA issued an official {scale_code} ({r_label}) radio blackout {mode_word}. "
                "High-frequency radio signals on the sunlit side of Earth may experience temporary degradation or brief blackouts."
            ),
            potential_technology_impacts=map_radio_blackout_impacts(r_lvl),
            confidence_and_limitations="Official NOAA SWPC alert. Effects are restricted to sunlit radio paths and depend on frequency.",
            source_reference=source_reference,
        )

    if scale_code.startswith("S") and len(scale_code) == 2 and scale_code[1].isdigit():
        s_lvl = int(scale_code[1])
        s_label, s_desc = NOAA_S_SCALE[s_lvl]
        mode_word = "forecast/watch" if observed_or_forecast == "Forecast" else "observed alert"
        return SpaceWeatherExplanation(
            official_classification=f"{scale_code} ({s_label})",
            observed_or_forecast=observed_or_forecast,
            technical_explanation=s_desc,
            simple_explanation=(
                f"NOAA issued an official {scale_code} ({s_label}) solar radiation storm {mode_word}. "
                "Elevated energetic protons mainly affect polar high-frequency radio and high-altitude polar aviation monitoring."
            ),
            potential_technology_impacts=map_radiation_storm_impacts(s_lvl),
            confidence_and_limitations="Official NOAA SWPC alert. Effects are concentrated in polar regions and orbital altitudes.",
            source_reference=source_reference,
        )

    first_lines = " ".join(line.strip() for line in message.splitlines()[:4] if line.strip())
    return SpaceWeatherExplanation(
        official_classification="Not classified",
        observed_or_forecast=observed_or_forecast,
        technical_explanation=first_lines[:350] or "Official NOAA SWPC operational bulletin.",
        simple_explanation=(
            f"NOAA SWPC issued an operational {observed_or_forecast.lower()} notice without a G/R/S storm level. "
            "These bulletins track solar wind conditions, electron flux, or magnetometer warnings for technical operators."
        ),
        potential_technology_impacts=map_unclassified_impacts(
            "This NOAA bulletin does not specify a G-, R-, or S-scale severity classification."
        ),
        confidence_and_limitations="Operational advisory without a numbered NOAA storm scale.",
        source_reference=source_reference,
    )
