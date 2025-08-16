"""Tests for Dagster assets."""

from unittest.mock import Mock, patch

import pytest
from mp4_scanner.defs.assets import mp4_scan_results


@patch("mp4_scanner.defs.assets.load_config")
@patch("mp4_scanner.defs.assets.setup_logging")
@patch("mp4_scanner.defs.assets.get_dagster_logger")
def test_mp4_scan_results_asset(mock_logger, mock_setup_logging, mock_load_config):
    """Test mp4_scan_results asset."""
    # Mock configuration
    mock_config = {
        "scanner": {"log_level": "INFO"},
        "monitor_folders": [
            {
                "name": "test_task",
                "source_folder": "/test/source",
                "destination_folder": "/test/dest",
                "enabled": True,
            }
        ],
        "advanced": {},
    }
    mock_load_config.return_value = mock_config

    # Mock logger
    mock_logger_instance = Mock()
    mock_logger.return_value = mock_logger_instance

    # Mock context
    context = Mock()

    # Test asset execution
    with patch("mp4_scanner.defs.assets.scan_and_move_all_folders") as mock_scan:
        mock_scan.return_value = {
            "scan_time": "2024-01-01T00:00:00",
            "total_tasks": 1,
            "total_moved": 0,
            "total_failed": 0,
            "task_results": [],
        }

        result = mp4_scan_results(context)

        assert result["total_tasks"] == 1
        mock_setup_logging.assert_called_once_with("INFO")
        mock_scan.assert_called_once_with(mock_logger_instance)
