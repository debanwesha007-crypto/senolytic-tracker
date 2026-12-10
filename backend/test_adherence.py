
from datetime import date, timedelta


def is_scheduled(protocol, day):
    """Check whether a protocol is scheduled on a particular day."""
    if day < protocol["start_date"]:
        return False

    if protocol["schedule_type"] == "daily":
        return True

    on_days = protocol["cycle_on_days"] or 0
    off_days = protocol["cycle_off_days"] or 0
    cycle_length = on_days + off_days

    if cycle_length <= 0:
        return False

    day_index = (day - protocol["start_date"]).days
    return day_index % cycle_length < on_days


def calculate_adherence(protocols, logged_days, today):
    """Calculate adherence using unique scheduled days."""
    total_expected = 0
    total_logged = 0
    results = []

    for protocol in protocols:
        expected_days = set()

        if protocol["start_date"] <= today:
            current = protocol["start_date"]

            while current <= today:
                if is_scheduled(protocol, current):
                    expected_days.add(current)

                current += timedelta(days=1)

        actual_days = logged_days.get(protocol["id"], set())

        # Ignore future and unscheduled logs.
        completed_days = expected_days.intersection(actual_days)

        expected = len(expected_days)
        logged = len(completed_days)

        total_expected += expected
        total_logged += logged

        results.append({
            "protocol": protocol["name"],
            "expected": expected,
            "logged": logged,
            "adherence": round(logged / expected * 100, 1)
            if expected else 0,
        })

    overall = (
        round(total_logged / total_expected * 100, 1)
        if total_expected else 0
    )

    return {
        "adherence": overall,
        "expected": total_expected,
        "logged": total_logged,
        "protocols": results,
    }


def calculate_streak(protocols, logged_days, today):
    """
    Count consecutive completed scheduled days.

    Rules:
    - Skip days when no protocol is scheduled.
    - Every protocol scheduled on a day must be logged.
    - An incomplete current day does not break the previous streak.
    - Stop at the earliest protocol start date.
    """
    if not protocols:
        return 0

    streak = 0
    check_day = today
    earliest_start = min(p["start_date"] for p in protocols)

    while check_day >= earliest_start:

        scheduled_protocols = [
            p for p in protocols
            if is_scheduled(p, check_day)
        ]

        # No protocol scheduled today: skip the day.
        if not scheduled_protocols:
            check_day -= timedelta(days=1)
            continue

        completed = all(
            check_day in logged_days.get(p["id"], set())
            for p in scheduled_protocols
        )

        # Do not count an incomplete current day.
        if check_day == today and not completed:
            check_day -= timedelta(days=1)
            continue

        # A missed historical scheduled day breaks the streak.
        if not completed:
            break

        streak += 1
        check_day -= timedelta(days=1)

    return streak


class TestAdherence:

    def setup_method(self):
        self.today = date(2026, 12, 9)

        self.daily_protocol = {
            "id": 1,
            "name": "Daily protocol",
            "schedule_type": "daily",
            "cycle_on_days": None,
            "cycle_off_days": None,
            "start_date": self.today - timedelta(days=4),
        }

        self.cycle_protocol = {
            "id": 2,
            "name": "Cycle protocol",
            "schedule_type": "cycle",
            "cycle_on_days": 2,
            "cycle_off_days": 2,
            "start_date": self.today - timedelta(days=4),
        }

    def test_daily_adherence(self):
        logged = {
            1: {
                self.today - timedelta(days=i)
                for i in range(5)
            }
        }

        result = calculate_adherence(
            [self.daily_protocol],
            logged,
            self.today,
        )

        assert result["expected"] == 5
        assert result["logged"] == 5
        assert result["adherence"] == 100.0

    def test_missed_scheduled_day(self):
        logged = {
            1: {
                self.today,
                self.today - timedelta(days=1),
            }
        }

        result = calculate_adherence(
            [self.daily_protocol],
            logged,
            self.today,
        )

        assert result["expected"] == 5
        assert result["logged"] == 2
        assert result["adherence"] == 40.0

    def test_cycle_schedule(self):
        logged = {
            2: {
                self.today - timedelta(days=4),
                self.today - timedelta(days=3),
                self.today - timedelta(days=1),
                self.today,
            }
        }

        result = calculate_adherence(
            [self.cycle_protocol],
            logged,
            self.today,
        )

        assert result["expected"] == 3
        assert result["logged"] == 3
        assert result["adherence"] == 100.0

    def test_future_protocol(self):
        future_protocol = {
            **self.daily_protocol,
            "start_date": self.today + timedelta(days=5),
        }

        result = calculate_adherence(
            [future_protocol],
            {},
            self.today,
        )

        assert result["expected"] == 0
        assert result["logged"] == 0

    def test_future_logs_are_ignored(self):
        logged = {
            1: {
                self.today,
                self.today + timedelta(days=1),
                self.today + timedelta(days=2),
            }
        }

        result = calculate_adherence(
            [self.daily_protocol],
            logged,
            self.today,
        )

        assert result["expected"] == 5
        assert result["logged"] == 1

    def test_streak_daily_schedule(self):
        logged = {
            1: {
                self.today - timedelta(days=i)
                for i in range(5)
            }
        }

        streak = calculate_streak(
            [self.daily_protocol],
            logged,
            self.today,
        )

        assert streak == 5

    def test_streak_skips_unscheduled_cycle_days(self):
        logged = {
            2: {
                self.today,
                self.today - timedelta(days=4),
                self.today - timedelta(days=3),
            }
        }

        streak = calculate_streak(
            [self.cycle_protocol],
            logged,
            self.today,
        )

        assert streak == 3

    def test_multiple_protocols_require_all_scheduled_logs(self):
        second_protocol = {
            **self.daily_protocol,
            "id": 3,
            "name": "Second daily protocol",
        }

        logged = {
            1: {
                self.today,
                self.today - timedelta(days=1),
            },
            3: {
                self.today,
            },
        }

        streak = calculate_streak(
            [self.daily_protocol, second_protocol],
            logged,
            self.today,
        )

        assert streak == 1

    def test_empty_protocols(self):
        assert calculate_streak([], {}, self.today) == 0

    def test_incomplete_today_uses_previous_streak(self):
        logged = {
            1: {
                self.today - timedelta(days=1),
                self.today - timedelta(days=2),
            }
        }

        streak = calculate_streak(
            [self.daily_protocol],
            logged,
            self.today,
        )

        assert streak == 2
