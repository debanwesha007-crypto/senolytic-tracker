from datetime import date, timedelta

POST_WINDOW_DAYS = 14


def compute_phases(on_days: set, start: date, end: date, post_days: int = POST_WINDOW_DAYS) -> dict:
    """
    Tags every day between start and end as:
      "on"       - a senolytic dose was logged that day
      "post"     - within `post_days` days after the most recent "on" day
      "baseline" - everything else
    Built from what the user actually logged, not from the planned schedule.
    """
    phases = {}
    last_on = None
    d = start
    while d <= end:
        if d in on_days:
            phases[d] = "on"
            last_on = d
        elif last_on is not None and (d - last_on).days <= post_days:
            phases[d] = "post"
        else:
            phases[d] = "baseline"
        d += timedelta(days=1)
    return phases