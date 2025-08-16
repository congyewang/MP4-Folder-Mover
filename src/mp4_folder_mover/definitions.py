"""Dagster definitions for MP4 scanner."""

from dagster import Definitions

from .defs.assets import mp4_scan_results
from .defs.jobs import mp4_scanner_job
from .defs.schedules import mp4_scanner_schedule

defs = Definitions(
    assets=[mp4_scan_results],
    jobs=[mp4_scanner_job],
    schedules=[mp4_scanner_schedule],
)
