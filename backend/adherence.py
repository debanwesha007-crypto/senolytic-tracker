
from datetime import date, timedelta


def is_scheduled(protocol, day: date) -> bool:
    """Determine whether a protocol is scheduled on a given date."""

    if day < protocol.start_date:
        return False

    if protocol.schedule_type == "daily":
        return True

    if protocol.schedule_type == "cycle":
        on_days = protocol.cycle_on_days or 0
        off_days = protocol.cycle_off_days or 0
        cycle_length = on_days + off_days

        if on_days <= 0 or off_days <= 0:
            return False

        day_index = (day - protocol.start_date).days

        return day_index % cycle_length < on_days

    return False


def calculate_adherence(
    protocols,
    doses,
    today: date | None = None,
) -> dict:
    """
    Calculate adherence from scheduled protocol-days
    versus unique days with recorded doses.

    Only active protocols are included.
    Future dose records are ignored.
    """

    today = today or date.today()

    active_protocols = [
        protocol for protocol in protocols
        if protocol.active
    ]

    logged_by_protocol = {}

    for dose in doses:
        dose_day = dose.taken_at.date()

        if dose_day > today:
            continue

        logged_by_protocol.setdefault(
            dose.protocol_id, set()
        ).add(dose_day)

    total_expected = 0
    total_logged = 0
    protocol_results = []

    for protocol in active_protocols:
        expected_days = set()

        if protocol.start_date <= today:
            current = protocol.start_date

            while current <= today:
                if is_scheduled(protocol, current):
                    expected_days.add(current)

                current += timedelta(days=1)

        logged_days = logged_by_protocol.get(
            protocol.id, set()
        )

        completed_days = expected_days.intersection(
            logged_days
        )

        expected_count = len(expected_days)
        logged_count = len(completed_days)

        adherence = (
            round(logged_count / expected_count * 100, 1)
            if expected_count else 0
        )

        total_expected += expected_count
        total_logged += logged_count

        protocol_results.append({
            "protocol_id": protocol.id,
            "protocol": protocol.name,
            "expected": expected_count,
            "logged": logged_count,
            "adherence": adherence,
        })

    overall = (
        round(total_logged / total_expected * 100, 1)
        if total_expected else 0
    )

    streak = calculate_streak(
        active_protocols,
        logged_by_protocol,
        today,
    )

    return {
        "adherence": overall,
        "expected": total_expected,
        "logged": total_logged,
        "streak": streak,
        "protocols": protocol_results,
    }


def calculate_streak(
    protocols,
    logged_by_protocol: dict,
    today: date,
) -> int:
    """
    Count consecutive completed scheduled days.

    Rules:
    - Every active protocol scheduled that day must be logged.
    - Unscheduled days are skipped.
    - An incomplete current day does not break the previous streak.
    - Historical missed scheduled days break the streak.
    """

    if not protocols:
        return 0

    earliest_start = min(
        protocol.start_date for protocol in protocols
    )

    streak = 0
    check_day = today

    while check_day >= earliest_start:

        scheduled_protocols = [
            protocol
            for protocol in protocols
            if is_scheduled(protocol, check_day)
        ]

        if not scheduled_protocols:
            check_day -= timedelta(days=1)
            continue

        completed = all(
            check_day in logged_by_protocol.get(
                protocol.id, set()
            )
            for protocol in scheduled_protocols
        )

        if check_day == today and not completed:
            check_day -= timedelta(days=1)
            continue

        if not completed:
            break

        streak += 1
        check_day -= timedelta(days=1)

    return streak
