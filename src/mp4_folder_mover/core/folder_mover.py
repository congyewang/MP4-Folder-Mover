"""Folder moving functionality."""

import shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from ..config.config_loader import MonitorFolderConfig


def move_folders(
    monitor_config: MonitorFolderConfig,
    folders_to_move: List[str],
    logger,
    advanced_config: Dict[str, Any] = None,
) -> Dict[str, Any]:
    """Move folders to destination location.

    Args:
        monitor_config: Monitor configuration
        folders_to_move: List of folder paths to move
        logger: Logger instance
        advanced_config: Advanced configuration options

    Returns:
        Dictionary containing move operation results
    """
    destination_path = Path(monitor_config.destination_folder)

    # Ensure destination folder exists
    destination_path.mkdir(parents=True, exist_ok=True)

    results = {
        "task_name": monitor_config.name,
        "moved_count": 0,
        "failed_count": 0,
        "moved_folders": [],
        "failed_folders": [],
    }

    # Get conflict resolution strategy
    conflict_resolution = "rename"
    if advanced_config and "conflict_resolution" in advanced_config:
        conflict_resolution = advanced_config["conflict_resolution"]

    for folder_path in folders_to_move:
        try:
            source_folder = Path(folder_path)
            folder_name = source_folder.name
            destination_folder = destination_path / folder_name

            # Handle destination folder conflicts
            if destination_folder.exists():
                if conflict_resolution == "rename":
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    destination_folder = destination_path / f"{folder_name}_{timestamp}"
                elif conflict_resolution == "skip":
                    logger.info(
                        f"[{monitor_config.name}] Skipping existing folder: {destination_folder}"
                    )
                    continue
                elif conflict_resolution == "overwrite":
                    shutil.rmtree(str(destination_folder))

            # Create backup (if enabled)
            if advanced_config and advanced_config.get("create_backup", False):
                backup_path = (
                    destination_path
                    / f"backup_{folder_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                )
                shutil.copytree(str(source_folder), str(backup_path))
                logger.info(f"[{monitor_config.name}] Created backup: {backup_path}")

            # Move folder
            shutil.move(str(source_folder), str(destination_folder))

            logger.info(
                f"[{monitor_config.name}] Successfully moved folder: {source_folder} -> {destination_folder}"
            )
            results["moved_count"] += 1
            results["moved_folders"].append(
                {"source": str(source_folder), "destination": str(destination_folder)}
            )

        except Exception as e:
            logger.error(
                f"[{monitor_config.name}] Failed to move folder {folder_path}: {str(e)}"
            )
            results["failed_count"] += 1
            results["failed_folders"].append({"folder": folder_path, "error": str(e)})

    logger.info(
        f"[{monitor_config.name}] Move operation completed - Success: {results['moved_count']}, Failed: {results['failed_count']}"
    )
    return results
