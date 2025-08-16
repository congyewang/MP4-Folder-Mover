"""Dagster jobs for MP4 scanner."""

from dagster import job

from .assets import mp4_scan_results


@job
def mp4_scanner_job() -> None:
    """MP4 scanner job."""
    mp4_scan_results()
