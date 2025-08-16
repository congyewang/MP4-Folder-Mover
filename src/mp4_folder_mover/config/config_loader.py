"""Configuration loading and management."""

from pathlib import Path
from typing import Any, Dict, List

import toml
from dagster import Config


class MonitorFolderConfig(Config):
    """Configuration for a single monitor folder."""

    name: str
    source_folder: str
    destination_folder: str
    enabled: bool = True


class MP4ScannerConfig(Config):
    """Main scanner configuration."""

    scan_interval_minutes: int = 30
    log_level: str = "INFO"
    monitor_folders: List[MonitorFolderConfig]
    concurrent_processing: bool = True


def load_config(config_path: str = "config.toml") -> Dict[str, Any]:
    """Load TOML configuration file.

    Args:
        config_path (str): Path to the configuration file

    Returns:
        Dict[str, Any]: Dictionary containing the configuration

    Raises:
        FileNotFoundError: If config file doesn't exist, creates default
    """
    config_file = Path(config_path)

    try:
        with open(config_file, "r", encoding="utf-8") as f:
            config = toml.load(f)
        return config
    except FileNotFoundError:
        # Create default configuration file
        default_config = {
            "scanner": {
                "scan_interval_minutes": 30,
                "log_level": "INFO",
                "concurrent_processing": True,
            },
            "monitor_folders": [
                {
                    "name": "监控任务A",
                    "source_folder": "./folderA",
                    "destination_folder": "./folderA_destination",
                    "enabled": True,
                },
                {
                    "name": "监控任务B",
                    "source_folder": "./folderB",
                    "destination_folder": "./folderB_destination",
                    "enabled": True,
                },
                {
                    "name": "监控任务C",
                    "source_folder": "./folderC",
                    "destination_folder": "./folderC_destination",
                    "enabled": True,
                },
            ],
            "advanced": {
                "create_backup": False,
                "conflict_resolution": "rename",
                "additional_video_extensions": [".avi", ".mkv", ".mov", ".wmv"],
                "recursive_scan": False,
            },
        }

        with open(config_file, "w", encoding="utf-8") as f:
            toml.dump(default_config, f)

        print(f"Created default configuration file: {config_file}")
        return default_config


def get_monitor_configs(config_data: Dict[str, Any]) -> List[MonitorFolderConfig]:
    """Extract monitor folder configurations.

    Args:
        config_data (Dict[str, Any]): Raw configuration dictionary

    Returns:
        List[MonitorFolderConfig]: List of MonitorFolderConfig instances
    """
    monitor_folders_data = config_data.get("monitor_folders", [])
    return [MonitorFolderConfig(**folder_data) for folder_data in monitor_folders_data]
