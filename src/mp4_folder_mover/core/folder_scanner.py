"""Folder scanning functionality."""

from pathlib import Path
from typing import List, Dict, Any
from ..config.config_loader import MonitorFolderConfig


def scan_folders_for_mp4(
    monitor_config: MonitorFolderConfig, logger, advanced_config: Dict[str, Any] = None
) -> List[str]:
    """Scan source folder for subfolders containing MP4 files.

    Args:
        monitor_config: Monitor configuration
        logger: Logger instance
        advanced_config: Advanced configuration options

    Returns:
        List of folder paths containing MP4 files
    """
    source_path = Path(monitor_config.source_folder)

    if not source_path.exists():
        logger.warning(
            f"[{monitor_config.name}] Source folder does not exist: {source_path}"
        )
        return []

    folders_with_mp4 = []

    # Get supported video file extensions
    video_extensions = [".mp4", ".MP4"]
    if advanced_config and "additional_video_extensions" in advanced_config:
        video_extensions.extend(advanced_config["additional_video_extensions"])

    # Iterate through all subfolders in source folder
    for item in source_path.iterdir():
        if item.is_dir():
            # Look for video files in subfolder
            video_files = []
            for ext in video_extensions:
                video_files.extend(list(item.glob(f"*{ext}")))

            if video_files:
                folders_with_mp4.append(str(item))
                logger.info(
                    f"[{monitor_config.name}] Found folder with video files: {item}"
                )
                logger.info(
                    f"[{monitor_config.name}]   Video file count: {len(video_files)}"
                )

                # Show found video file names
                for video_file in video_files[:3]:  # Only show first 3
                    logger.info(f"[{monitor_config.name}]   - {video_file.name}")
                if len(video_files) > 3:
                    logger.info(
                        f"[{monitor_config.name}]   - ... and {len(video_files)-3} more files"
                    )

    logger.info(
        f"[{monitor_config.name}] Total found {len(folders_with_mp4)} folders with video files"
    )
    return folders_with_mp4
