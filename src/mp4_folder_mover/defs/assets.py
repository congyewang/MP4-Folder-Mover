"""Dagster assets for MP4 scanner."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import Any, Dict

from dagster import asset, get_dagster_logger

from ..config.config_loader import get_monitor_configs, load_config
from ..core.folder_mover import move_folders
from ..core.folder_scanner import scan_folders_for_mp4
from ..utils.logging import setup_logging


def process_single_monitor_task(
    monitor_config, advanced_config: Dict[str, Any], logger
) -> Dict[str, Any]:
    """Process a single monitor task.

    Args:
        monitor_config: Monitor folder configuration
        advanced_config: Advanced configuration options
        logger: Logger instance

    Returns:
        Dictionary containing task results
    """
    if not monitor_config.enabled:
        logger.info(f"[{monitor_config.name}] Task disabled, skipping")
        return {
            "task_name": monitor_config.name,
            "enabled": False,
            "folders_found": 0,
            "move_results": None,
        }

    # Scan folders
    folders_with_mp4 = scan_folders_for_mp4(monitor_config, logger, advanced_config)

    # Move folders
    move_results = None
    if folders_with_mp4:
        move_results = move_folders(
            monitor_config, folders_with_mp4, logger, advanced_config
        )
    else:
        logger.info(f"[{monitor_config.name}] No folders containing video files found")

    return {
        "task_name": monitor_config.name,
        "enabled": True,
        "folders_found": len(folders_with_mp4),
        "move_results": move_results,
    }


def scan_and_move_all_folders(logger) -> Dict[str, Any]:
    """Scan and move all configured folders.

    Args:
        logger: Logger instance

    Returns:
        Dictionary containing overall results
    """
    # Load configuration
    config_data = load_config()

    # Parse configuration
    scanner_config = config_data.get("scanner", {})
    advanced_config = config_data.get("advanced", {})
    monitor_configs = get_monitor_configs(config_data)

    # Process all monitor tasks
    all_results = []
    total_moved = 0
    total_failed = 0

    concurrent_processing = scanner_config.get("concurrent_processing", True)

    if concurrent_processing and len(monitor_configs) > 1:
        # Concurrent processing
        logger.info(
            f"Starting concurrent processing of {len(monitor_configs)} monitor tasks..."
        )
        with ThreadPoolExecutor(max_workers=min(len(monitor_configs), 4)) as executor:
            # Submit all tasks
            future_to_config = {
                executor.submit(
                    process_single_monitor_task, config, advanced_config, logger
                ): config
                for config in monitor_configs
            }

            # Collect results
            for future in as_completed(future_to_config):
                config = future_to_config[future]
                try:
                    result = future.result()
                    all_results.append(result)

                    if result["move_results"]:
                        total_moved += result["move_results"]["moved_count"]
                        total_failed += result["move_results"]["failed_count"]

                except Exception as exc:
                    logger.error(f"Task {config.name} generated exception: {exc}")
                    all_results.append(
                        {
                            "task_name": config.name,
                            "enabled": True,
                            "folders_found": 0,
                            "move_results": None,
                            "error": str(exc),
                        }
                    )
    else:
        # Sequential processing
        logger.info("Starting sequential processing of all monitor tasks...")
        for monitor_config in monitor_configs:
            result = process_single_monitor_task(
                monitor_config, advanced_config, logger
            )
            all_results.append(result)

            if result["move_results"]:
                total_moved += result["move_results"]["moved_count"]
                total_failed += result["move_results"]["failed_count"]

    logger.info(
        f"All monitor tasks completed - Total moved: {total_moved}, Total failed: {total_failed}"
    )

    return {
        "scan_time": datetime.now().isoformat(),
        "total_tasks": len(monitor_configs),
        "total_moved": total_moved,
        "total_failed": total_failed,
        "task_results": all_results,
    }


@asset
def mp4_scan_results(context) -> Dict[str, Any]:
    """MP4 scan results asset.

    Returns:
        Dictionary containing scan and move results
    """
    # Set up logging
    config_data = load_config()
    scanner_config = config_data.get("scanner", {})
    setup_logging(scanner_config.get("log_level", "INFO"))

    # Use Dagster logger
    logger = get_dagster_logger()

    return scan_and_move_all_folders(logger)
