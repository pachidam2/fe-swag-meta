"""
Utility Functions Module

This module provides common utility functions for logging, configuration,
and other helper operations used throughout the project.
"""

import os
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv


def setup_logging(verbose: bool = False) -> None:
    """
    Set up logging configuration for the application.
    
    Args:
        verbose: Enable verbose logging if True
    """
    # Determine log level
    log_level = logging.DEBUG if verbose else logging.INFO
    
    # Configure logging
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('fenegro_scraper.log', encoding='utf-8')
        ]
    )
    
    # Set specific logger levels
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)
    
    logging.info(f"Logging configured with level: {logging.getLevelName(log_level)}")


def load_config(config_file: str = '.env') -> None:
    """
    Load configuration from environment file.
    
    Args:
        config_file: Path to the configuration file
    """
    config_path = Path(config_file)
    
    if config_path.exists():
        load_dotenv(config_path)
        logging.info(f"Configuration loaded from {config_path}")
    else:
        logging.warning(f"Configuration file not found: {config_path}")
        logging.info("Using default configuration values")


def get_config_value(key: str, default: Any = None) -> Any:
    """
    Get configuration value from environment variables.
    
    Args:
        key: Configuration key
        default: Default value if key not found
        
    Returns:
        Configuration value or default
    """
    return os.getenv(key, default)


def ensure_directory(path: str) -> Path:
    """
    Ensure a directory exists, creating it if necessary.
    
    Args:
        path: Directory path
        
    Returns:
        Path object for the directory
    """
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing or replacing invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Replace invalid characters with underscores
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    filename = filename.strip(' .')
    
    # Limit length
    if len(filename) > 200:
        filename = filename[:200]
    
    return filename


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.2f} {size_names[i]}"


def count_files_in_directory(directory: Path, pattern: str = "*") -> int:
    """
    Count files in a directory matching a pattern.
    
    Args:
        directory: Directory to count files in
        pattern: File pattern to match
        
    Returns:
        Number of matching files
    """
    if not directory.exists() or not directory.is_dir():
        return 0
    
    return len(list(directory.glob(pattern)))


def get_file_info(file_path: Path) -> Dict[str, Any]:
    """
    Get detailed information about a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Dictionary with file information
    """
    if not file_path.exists():
        return {"exists": False}
    
    stat = file_path.stat()
    
    return {
        "exists": True,
        "name": file_path.name,
        "size": stat.st_size,
        "size_formatted": format_file_size(stat.st_size),
        "created": stat.st_ctime,
        "modified": stat.st_mtime,
        "is_file": file_path.is_file(),
        "is_dir": file_path.is_dir(),
        "extension": file_path.suffix
    }


def validate_json_file(file_path: Path) -> bool:
    """
    Validate that a file contains valid JSON.
    
    Args:
        file_path: Path to the JSON file
        
    Returns:
        True if valid JSON, False otherwise
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            import json
            json.load(f)
        return True
    except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError):
        return False


def create_backup(file_path: Path, backup_dir: Path = None) -> Optional[Path]:
    """
    Create a backup of a file.
    
    Args:
        file_path: Path to the file to backup
        backup_dir: Directory to store backup (defaults to same directory)
        
    Returns:
        Path to the backup file, or None if failed
    """
    if not file_path.exists():
        logging.warning(f"Cannot backup non-existent file: {file_path}")
        return None
    
    try:
        if backup_dir is None:
            backup_dir = file_path.parent
        
        ensure_directory(backup_dir)
        
        # Create backup filename with timestamp
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{file_path.stem}_{timestamp}{file_path.suffix}"
        backup_path = backup_dir / backup_name
        
        # Copy file
        import shutil
        shutil.copy2(file_path, backup_path)
        
        logging.info(f"Backup created: {backup_path}")
        return backup_path
        
    except Exception as e:
        logging.error(f"Failed to create backup: {e}")
        return None


def cleanup_old_files(directory: Path, pattern: str, max_age_hours: int = 24) -> int:
    """
    Clean up old files in a directory.
    
    Args:
        directory: Directory to clean
        pattern: File pattern to match
        max_age_hours: Maximum age of files to keep in hours
        
    Returns:
        Number of files removed
    """
    if not directory.exists():
        return 0
    
    import time
    current_time = time.time()
    max_age_seconds = max_age_hours * 3600
    
    removed_count = 0
    
    try:
        for file_path in directory.glob(pattern):
            if file_path.is_file():
                file_age = current_time - file_path.stat().st_mtime
                if file_age > max_age_seconds:
                    file_path.unlink()
                    removed_count += 1
                    logging.debug(f"Removed old file: {file_path}")
        
        if removed_count > 0:
            logging.info(f"Cleaned up {removed_count} old files from {directory}")
        
        return removed_count
        
    except Exception as e:
        logging.error(f"Error during cleanup: {e}")
        return 0


def get_project_root() -> Path:
    """
    Get the project root directory.
    
    Returns:
        Path to the project root
    """
    # Look for common project indicators
    current_dir = Path.cwd()
    
    # Check if we're in the project root
    if (current_dir / "main.py").exists() and (current_dir / "requirements.txt").exists():
        return current_dir
    
    # Look for project structure in parent directories
    for parent in current_dir.parents:
        if (parent / "main.py").exists() and (parent / "requirements.txt").exists():
            return parent
    
    # Fallback to current directory
    return current_dir


def setup_project_structure() -> Dict[str, Path]:
    """
    Set up the project directory structure.
    
    Returns:
        Dictionary mapping directory names to Path objects
    """
    project_root = get_project_root()
    
    directories = {
        'root': project_root,
        'src': project_root / 'src',
        'data': project_root / 'data',
        'output': project_root / 'output',
        'tests': project_root / 'tests',
        'logs': project_root / 'logs'
    }
    
    # Create directories if they don't exist
    for name, path in directories.items():
        if name != 'root':  # Don't create root directory
            ensure_directory(path)
    
    return directories


def check_dependencies() -> Dict[str, bool]:
    """
    Check if all required dependencies are available.
    
    Returns:
        Dictionary mapping dependency names to availability status
    """
    dependencies = {
        'pandas': False,
        'openpyxl': False,
        'click': False,
        'rich': False,
        'tabulate': False
    }
    
    try:
        import pandas
        dependencies['pandas'] = True
    except ImportError:
        pass
    
    try:
        import openpyxl
        dependencies['openpyxl'] = True
    except ImportError:
        pass
    
    try:
        import click
        dependencies['click'] = True
    except ImportError:
        pass
    
    try:
        import rich
        dependencies['rich'] = True
    except ImportError:
        pass
    
    try:
        import tabulate
        dependencies['tabulate'] = True
    except ImportError:
        pass
    
    return dependencies


def print_dependency_status() -> None:
    """Print the status of all dependencies."""
    dependencies = check_dependencies()
    
    print("Dependency Status:")
    print("=" * 50)
    
    for dep, available in dependencies.items():
        status = "✅ Available" if available else "❌ Missing"
        print(f"{dep:15} {status}")
    
    missing = [dep for dep, available in dependencies.items() if not available]
    if missing:
        print(f"\nMissing dependencies: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt")
    else:
        print("\nAll dependencies are available! 🎉")
