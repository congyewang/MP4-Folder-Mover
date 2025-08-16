"""Standalone script to run MP4 scanner once."""

import logging
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from mp4_scanner.config.config_loader import get_monitor_configs, load_config
from mp4_scanner.defs.assets import process_single_monitor_task
from mp4_scanner.utils.logging import setup_logging


def run_once():
    """Execute MP4 scanner once manually."""
    print("Starting MP4 folder scanner...")

    # Load configuration
    config_data = load_config()
    scanner_config = config_data.get("scanner", {})
    advanced_config = config_data.get("advanced", {})
    monitor_configs = get_monitor_configs(config_data)

    # Set up logging
    setup_logging(scanner_config.get("log_level", "INFO"))
    logger = logging.getLogger(__name__)

    try:
        if not monitor_configs:
            print("No monitor folders configured")
            return

        print(f"Starting processing of {len(monitor_configs)} monitor tasks...")

        # Process all monitor tasks
        all_results = []
        total_moved = 0
        total_failed = 0
        total_found = 0

        for monitor_config in monitor_configs:
            print(f"\nProcessing task: {monitor_config.name}")
            result = process_single_monitor_task(
                monitor_config, advanced_config, logger
            )
            all_results.append(result)

            total_found += result["folders_found"]
            if result["move_results"]:
                total_moved += result["move_results"]["moved_count"]
                total_failed += result["move_results"]["failed_count"]

        # Show summary results
        print(f"\n=== Scan Complete ===")
        print(f"Monitor tasks processed: {len(monitor_configs)}")
        print(f"Folders with videos found: {total_found}")
        print(f"Successfully moved: {total_moved}")
        print(f"Move failures: {total_failed}")

        # Show detailed results
        for result in all_results:
            if not result["enabled"]:
                print(f"\n[{result['task_name']}] Task disabled")
                continue

            print(f"\n[{result['task_name']}]:")
            print(f"  Folders found: {result['folders_found']}")

            if result["move_results"]:
                move_result = result["move_results"]
                print(f"  Successfully moved: {move_result['moved_count']}")
                print(f"  Move failures: {move_result['failed_count']}")

                if move_result["moved_folders"]:
                    print("  Moved folders:")
                    for moved in move_result["moved_folders"]:
                        print(
                            f"    {Path(moved['source']).name} -> {moved['destination']}"
                        )

                if move_result["failed_folders"]:
                    print("  Move failures:")
                    for failed in move_result["failed_folders"]:
                        print(f"    {Path(failed['folder']).name}: {failed['error']}")

    except Exception as e:
        logger.error(f"Error during scan execution: {str(e)}")
        print(f"Execution failed: {str(e)}")
        raise


if __name__ == "__main__":
    run_once()
