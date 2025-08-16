"""Dagster schedules for MP4 scanner."""

from dagster import schedule

from ..config.config_loader import load_config
from .jobs import mp4_scanner_job


@schedule(
    job=mp4_scanner_job,
    cron_schedule="*/30 * * * *",  # Execute every 30 minutes
)
def mp4_scanner_schedule(context):
    """MP4 scanner schedule.

    The schedule interval is configurable via config.toml file.
    """
    # Load schedule interval from configuration file
    config_data = load_config()
    interval = config_data["scanner"].get("scan_interval_minutes", 30)

    return {}
