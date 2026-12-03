"""Validated Calf Care domain logic: age tracking, smart milk calculator, and growth references."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

VETERINARY_MILK_DISCLAIMER = (
    "General veterinary nutrition guidance only (based on standard ~10% body-weight feeding and "
    "age-based step-down weaning). Always verify feeding plans with a qualified veterinarian, "
    "especially for newborn, premature, sick, or underweight calves."
)

HEALTH_RECORD_DISCLAIMER = (
    "Health records are for farm tracking only and do not replace professional veterinary diagnosis or treatment."
)

VALID_FEED_TYPES = {"whole_milk", "milk_replacer", "colostrum_transition"}


def parse_iso_date(value: str, field_name: str = "date") -> date:
    """Parse YYYY-MM-DD date string strictly."""
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except Exception as exc:
        raise ValueError(f"Invalid {field_name}. Expected YYYY-MM-DD format.") from exc


def calculate_age(dob_str: str, ref_date: date | None = None) -> dict[str, Any]:
    """Compute calf age in days, weeks, and months from date of birth."""
    dob = parse_iso_date(dob_str, "date of birth")
    today = ref_date or date.today()
    if dob > today:
        raise ValueError("Date of birth cannot be in the future.")

    age_days = (today - dob).days
    age_weeks = age_days // 7
    age_months = round(age_days / 30.4375, 1)

    if age_days == 0:
        display = "Newborn (0 days)"
    elif age_days < 14:
        display = f"{age_days} day{'s' if age_days != 1 else ''}"
    elif age_days < 60:
        rem_days = age_days % 7
        display = f"{age_weeks} week{'s' if age_weeks != 1 else ''}" + (
            f" {rem_days}d" if rem_days else ""
        ) + f" ({age_days} days)"
    else:
        whole_months = int(age_days // 30.4375)
        display = f"{whole_months} month{'s' if whole_months != 1 else ''} ({age_days} days)"

    return {
        "dob": dob.isoformat(),
        "age_days": age_days,
        "age_weeks": age_weeks,
        "age_months": age_months,
        "display": display,
    }


def calculate_milk_requirement(
    weight_kg: float,
    age_days: int,
    feeding_type: str = "whole_milk",
) -> dict[str, Any]:
    """
    Calculate age- and weight-appropriate daily milk feeding recommendation.

    Based on standard dairy calf nutrition:
    - Days 0-4: Colostrum/transition at ~10% of body weight, 3-4 small feedings/day.
    - Days 5-21: Early pre-weaning at ~10% of body weight (capped at 7.5 L/day), 3 feedings/day.
    - Days 22-42: Mid pre-weaning at ~10% of body weight (capped at 8.0 L/day), 2 feedings/day + starter.
    - Days 43-60: Step-down weaning at ~5% of body weight (capped at 4.5 L/day), 2 feedings/day.
    - Days 61-90: Late weaning transition at ~2.5% of body weight (capped at 2.5 L/day), 1 feeding/day.
    - >90 days: Weaned (0 L/day milk; solid starter/grower ration + forage + clean water).
    """
    if weight_kg <= 0 or weight_kg > 350:
        raise ValueError("Calf weight must be between 1 and 350 kg.")
    if age_days < 0 or age_days > 1825:
        raise ValueError("Calf age must be between 0 and 1825 days.")
    if feeding_type not in VALID_FEED_TYPES:
        raise ValueError(f"Unsupported feeding type. Choose one of: {', '.join(sorted(VALID_FEED_TYPES))}.")

    instructions: list[str] = []

    if age_days <= 4:
        stage_label = "Colostrum & Transition Stage (Days 0–4)"
        daily_liters = round(min(max(weight_kg * 0.10, 2.0), 5.0), 2)
        sessions_per_day = 3
        schedule_slots = [
            ("Morning", "06:30 – 07:30"),
            ("Afternoon", "13:00 – 14:00"),
            ("Evening", "19:30 – 20:30"),
        ]
        instructions = [
            "Feed high-quality colostrum within 2 hours of birth (and again at 6–8 hours) for passive immunity.",
            "Warm milk/colostrum to body temperature (37°C – 39°C) before feeding.",
            "Sanitize nipples, bottles, and buckets thoroughly after every session.",
        ]
    elif age_days <= 21:
        stage_label = "Early Pre-Weaning Stage (Days 5–21)"
        daily_liters = round(min(max(weight_kg * 0.10, 2.5), 7.5), 2)
        sessions_per_day = 3
        schedule_slots = [
            ("Morning", "06:30 – 07:30"),
            ("Afternoon", "13:00 – 14:00"),
            ("Evening", "19:00 – 20:00"),
        ]
        instructions = [
            "Maintain consistent feeding times and milk temperature (37°C – 39°C).",
            "Offer small handfuls of fresh calf starter grain and clean drinking water starting week 1.",
            "Watch for scours (diarrhea) or reduced appetite and contact a vet promptly if observed.",
        ]
    elif age_days <= 42:
        stage_label = "Mid Pre-Weaning Stage (Days 22–42)"
        daily_liters = round(min(max(weight_kg * 0.10, 3.0), 8.0), 2)
        sessions_per_day = 2
        schedule_slots = [
            ("Morning", "06:30 – 07:30"),
            ("Evening", "18:30 – 19:30"),
        ]
        instructions = [
            "Keep clean fresh water and palatable calf starter grain available free-choice all day.",
            "Avoid sudden changes in milk volume or temperature to prevent digestive upset.",
            "Ensure dry, draft-free bedding to support healthy weight gain.",
        ]
    elif age_days <= 60:
        stage_label = "Step-Down Weaning Stage (Days 43–60)"
        daily_liters = round(min(max(weight_kg * 0.05, 1.5), 4.5), 2)
        sessions_per_day = 2
        schedule_slots = [
            ("Morning", "06:30 – 07:30"),
            ("Evening", "18:30 – 19:30"),
        ]
        instructions = [
            "Gradually step down milk volume to stimulate dry calf starter intake.",
            "Calf should eat at least 1.0 kg/day of starter grain for 3 consecutive days before full weaning.",
            "Provide clean water and good-quality fine hay alongside starter feed.",
        ]
    elif age_days <= 90:
        stage_label = "Late Weaning Transition (Days 61–90)"
        daily_liters = round(min(max(weight_kg * 0.025, 1.0), 2.5), 2)
        sessions_per_day = 1
        schedule_slots = [
            ("Morning", "07:00 – 08:00"),
        ]
        instructions = [
            "Single morning milk feeding supports final transition to solid starter and forage.",
            "Discontinue milk once calf consistently consumes 1.0–1.5 kg/day of starter grain.",
            "Monitor body condition and weight weekly during weaning transition.",
        ]
    else:
        stage_label = "Post-Weaning Grower Stage (>90 Days)"
        daily_liters = 0.0
        sessions_per_day = 0
        schedule_slots = []
        instructions = [
            "Milk feeding is normally complete at this age.",
            "Provide balanced calf grower ration, clean forage/hay, mineral mix, and unlimited fresh water.",
            "Continue monthly weight checks and scheduled vaccinations.",
        ]

    if feeding_type == "milk_replacer" and daily_liters > 0:
        instructions.append(
            "For milk replacer, mix strictly according to the manufacturer's powder-to-water ratio (typically 125–150 g per liter of warm water)."
        )
    elif feeding_type == "colostrum_transition" and age_days > 4:
        instructions.append(
            "Transition smoothly from colostrum/transition milk to whole milk or quality milk replacer."
        )

    per_session = round(daily_liters / sessions_per_day, 2) if sessions_per_day > 0 else 0.0
    schedule = [
        {
            "session": session_name,
            "time_window": time_window,
            "liters": per_session,
        }
        for session_name, time_window in schedule_slots
    ]

    return {
        "weight_kg": round(weight_kg, 2),
        "age_days": age_days,
        "feeding_type": feeding_type,
        "stage_label": stage_label,
        "daily_milk_liters": daily_liters,
        "sessions_per_day": sessions_per_day,
        "liters_per_session": per_session,
        "schedule": schedule,
        "instructions": instructions,
        "disclaimer": VETERINARY_MILK_DISCLAIMER,
    }


def expected_reference_weight(age_days: int, birth_weight_kg: float) -> float:
    """
    Compute age-specific dairy calf reference target weight (kg).

    Uses realistic dairy calf target ADG benchmarks:
    - Days 0-30: ~0.55 kg/day
    - Days 31-90: ~0.70 kg/day
    - Days 91-365: ~0.75 kg/day
    """
    if age_days <= 0:
        return round(birth_weight_kg, 2)
    d1 = min(age_days, 30)
    d2 = max(0, min(age_days - 30, 60))
    d3 = max(0, age_days - 90)
    target = birth_weight_kg + (d1 * 0.55) + (d2 * 0.70) + (d3 * 0.75)
    return round(target, 2)


def build_growth_summary(
    calf: dict[str, Any],
    weight_records: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compute weight gain, ADG, and age-specific reference points from real weight records."""
    dob = parse_iso_date(calf["dob"], "date of birth")
    birth_weight = float(calf["birth_weight_kg"])
    sorted_records = sorted(weight_records, key=lambda r: r["recorded_date"])

    enriched_records: list[dict[str, Any]] = []
    prev_weight = birth_weight
    prev_date = dob

    for rec in sorted_records:
        rec_date = parse_iso_date(rec["recorded_date"], "recorded_date")
        age_at_record = max(0, (rec_date - dob).days)
        weight_kg = float(rec["weight_kg"])
        days_since_prev = max(1, (rec_date - prev_date).days) if rec_date > prev_date else 0
        interval_gain = round(weight_kg - prev_weight, 2)
        adg = round(interval_gain / days_since_prev, 3) if days_since_prev > 0 else None
        ref_weight = expected_reference_weight(age_at_record, birth_weight)

        enriched_records.append(
            {
                **rec,
                "age_days": age_at_record,
                "gain_since_birth_kg": round(weight_kg - birth_weight, 2),
                "interval_gain_kg": interval_gain,
                "adg_kg_per_day": adg,
                "reference_weight_kg": ref_weight,
            }
        )
        prev_weight = weight_kg
        prev_date = rec_date

    latest_weight = float(sorted_records[-1]["weight_kg"]) if sorted_records else birth_weight
    latest_age = (
        max(0, (parse_iso_date(sorted_records[-1]["recorded_date"]) - dob).days)
        if sorted_records
        else calculate_age(calf["dob"])["age_days"]
    )
    total_gain = round(latest_weight - birth_weight, 2)
    overall_adg = round(total_gain / latest_age, 3) if latest_age > 0 and sorted_records else None
    current_ref = expected_reference_weight(calculate_age(calf["dob"])["age_days"], birth_weight)

    return {
        "birth_weight_kg": birth_weight,
        "latest_weight_kg": latest_weight if sorted_records else None,
        "total_gain_kg": total_gain if sorted_records else None,
        "overall_adg_kg_per_day": overall_adg,
        "current_reference_weight_kg": current_ref,
        "records": enriched_records,
    }


def build_default_reminders(calf_id: str, calf_name: str, dob_str: str) -> list[dict[str, str]]:
    """Generate recommended starter reminders for a newly registered calf (all uncompleted)."""
    dob = parse_iso_date(dob_str, "date of birth")
    today = date.today()

    milestones = [
        ("Weight", f"Weekly weight check for {calf_name}", max(today + timedelta(days=7), dob + timedelta(days=7)), "08:00", "Record weight to track Average Daily Gain."),
        ("Deworming", f"Early deworming check for {calf_name}", max(today, dob + timedelta(days=14)), "09:00", "Consult vet on first deworming dose based on weight."),
        ("Vaccination", f"Starter vaccination review for {calf_name}", max(today, dob + timedelta(days=45)), "10:00", "Check local dairy vaccination schedule with your veterinarian."),
        ("Health Checkup", f"Weaning readiness checkup for {calf_name}", max(today, dob + timedelta(days=60)), "09:00", "Verify starter intake (>=1 kg/day) before stepping down milk."),
    ]
    return [
        {
            "calf_id": calf_id,
            "category": cat,
            "title": title,
            "due_date": due.isoformat(),
            "due_time": due_time,
            "notes": notes,
        }
        for cat, title, due, due_time, notes in milestones
    ]
