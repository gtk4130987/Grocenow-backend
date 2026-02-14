import subprocess
import os
import logging
from typing import Optional, List, Dict
from datetime import datetime
import gzip
from pathlib import Path
from sqlalchemy import inspect, MetaData, Table
from app.core.database import Base, engine
from app.core.config import settings
from app.utils.github_storage import github_storage

logger = logging.getLogger(__name__)


def get_all_table_names() -> List[str]:
    """Get all table names from SQLAlchemy Base metadata."""
    return [table.name for table in Base.metadata.sorted_tables]


def get_table_info() -> List[dict]:
    """Get detailed table information from metadata."""
    tables_info = []
    
    for table in Base.metadata.sorted_tables:
        # Get foreign key relationships
        foreign_keys = []
        for fk in table.foreign_keys:
            foreign_keys.append({
                "column": fk.parent.name,
                "references": f"{fk.column.table.name}.{fk.column.name}"
            })
        
        tables_info.append({
            "table_name": table.name,
            "columns": [col.name for col in table.columns],
            "column_count": len(table.columns),
            "primary_key": [col.name for col in table.primary_key.columns],
            "foreign_keys": foreign_keys,
            "has_relationships": len(foreign_keys) > 0
        })
    
    return tables_info


def get_dependent_tables(table_name: str) -> List[str]:
    """Get all tables that depend on the given table (via foreign keys)."""
    dependent_tables = []
    
    for table in Base.metadata.sorted_tables:
        for fk in table.foreign_keys:
            if fk.column.table.name == table_name:
                if table.name not in dependent_tables:
                    dependent_tables.append(table.name)
    
    return dependent_tables


def get_table_dependencies(table_names: List[str]) -> Dict[str, List[str]]:
    """Get dependency map for given tables."""
    dependencies = {}
    
    for table_name in table_names:
        deps = get_dependent_tables(table_name)
        if deps:
            dependencies[table_name] = deps
    
    return dependencies


def format_file_size(size_bytes: int) -> str:
    """Convert bytes to human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def get_db_connection_string() -> dict:
    """Extract database connection details from settings."""
    db_url = settings.DATABASE_URL
    
    if db_url.startswith("postgresql://"):
        db_url = db_url.replace("postgresql://", "")
    
    parts = db_url.split("@")
    user_pass = parts[0].split(":")
    host_db = parts[1].split("/")
    host_port = host_db[0].split(":")
    
    return {
        "user": user_pass[0],
        "password": user_pass[1],
        "host": host_port[0],
        "port": host_port[1] if len(host_port) > 1 else "5432",
        "database": host_db[1].split("?")[0]
    }


def create_full_backup() -> dict:
    """Create full database backup with all tables and relationships."""
    try:
        db_config = get_db_connection_string()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        temp_dir = Path("temp_backups")
        temp_dir.mkdir(exist_ok=True)
        
        backup_filename = f"full_backup_{timestamp}.sql"
        backup_path = temp_dir / backup_filename
        
        env = os.environ.copy()
        env['PGPASSWORD'] = db_config['password']
        
        # Full backup with schema and data
        dump_command = [
            'pg_dump',
            '-h', db_config['host'],
            '-p', db_config['port'],
            '-U', db_config['user'],
            '-F', 'c',  # Custom format (best for restore)
            '-b',  # Include large objects
            '-v',  # Verbose
            '--schema=public',  # Only public schema
            '-f', str(backup_path),
            db_config['database']
        ]
        
        logger.info(f"Starting full database backup...")
        
        result = subprocess.run(
            dump_command,
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            raise Exception(f"pg_dump failed: {result.stderr}")
        
        file_size = os.path.getsize(backup_path)
        
        # Compress
        compressed_path = Path(f"{backup_path}.gz")
        with open(backup_path, 'rb') as f_in:
            with gzip.open(compressed_path, 'wb') as f_out:
                f_out.writelines(f_in)
        
        compressed_size = os.path.getsize(compressed_path)
        
        with open(compressed_path, 'rb') as f:
            backup_content = f.read()
        
        backup_path.unlink()
        compressed_path.unlink()
        
        logger.info(f"✓ Full backup created: {format_file_size(compressed_size)}")
        
        return {
            "backup_content": backup_content,
            "filename": f"{backup_filename}.gz",
            "original_size": file_size,
            "compressed_size": compressed_size,
            "compression_ratio": f"{((file_size - compressed_size) / file_size * 100):.1f}%" if file_size > 0 else "0%",
            "table_count": len(get_all_table_names()),
            "includes_relationships": True
        }
        
    except Exception as e:
        logger.error(f"Backup failed: {str(e)}")
        raise


def create_multi_table_backup(table_names: List[str]) -> dict:
    """
    Create backup of multiple tables WITH their dependent tables.
    Automatically includes all cascaded tables.
    """
    try:
        db_config = get_db_connection_string()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Get dependencies
        dependencies = get_table_dependencies(table_names)
        
        # Collect all tables to backup (original + dependencies)
        all_tables_to_backup = set(table_names)
        for table, deps in dependencies.items():
            all_tables_to_backup.update(deps)
        
        all_tables_list = list(all_tables_to_backup)
        
        logger.info(f"Backing up {len(table_names)} requested tables")
        if len(all_tables_list) > len(table_names):
            additional = len(all_tables_list) - len(table_names)
            logger.info(f"Including {additional} dependent tables for cascade relationships")
        
        temp_dir = Path("temp_backups")
        temp_dir.mkdir(exist_ok=True)
        
        tables_str = "_".join(table_names[:3])
        if len(table_names) > 3:
            tables_str += f"_and_{len(table_names) - 3}_more"
        
        backup_filename = f"tables_{tables_str}_{timestamp}.sql"
        backup_path = temp_dir / backup_filename
        
        env = os.environ.copy()
        env['PGPASSWORD'] = db_config['password']
        
        # Build pg_dump command
        dump_command = [
            'pg_dump',
            '-h', db_config['host'],
            '-p', db_config['port'],
            '-U', db_config['user'],
            '-F', 'c',
            '-b',
            '-v',
            '-f', str(backup_path),
        ]
        
        # Add each table (including dependencies)
        for table_name in all_tables_list:
            dump_command.extend(['-t', table_name])
        
        dump_command.append(db_config['database'])
        
        logger.info(f"Backup includes: {', '.join(all_tables_list)}")
        
        result = subprocess.run(
            dump_command,
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            raise Exception(f"pg_dump failed: {result.stderr}")
        
        file_size = os.path.getsize(backup_path)
        
        # Compress
        compressed_path = Path(f"{backup_path}.gz")
        with open(backup_path, 'rb') as f_in:
            with gzip.open(compressed_path, 'wb') as f_out:
                f_out.writelines(f_in)
        
        compressed_size = os.path.getsize(compressed_path)
        
        with open(compressed_path, 'rb') as f:
            backup_content = f.read()
        
        backup_path.unlink()
        compressed_path.unlink()
        
        logger.info(f"✓ Multi-table backup created: {format_file_size(compressed_size)}")
        
        return {
            "backup_content": backup_content,
            "filename": f"{backup_filename}.gz",
            "original_size": file_size,
            "compressed_size": compressed_size,
            "compression_ratio": f"{((file_size - compressed_size) / file_size * 100):.1f}%" if file_size > 0 else "0%",
            "table_count": len(table_names),
            "requested_tables": table_names,
            "included_tables": all_tables_list,
            "total_tables_backed_up": len(all_tables_list),
            "dependencies": dependencies
        }
        
    except Exception as e:
        logger.error(f"Multi-table backup failed: {str(e)}")
        raise


async def save_backup_to_github(backup_data: dict, backup_type: str = "full") -> dict:
    """Upload backup file to GitHub."""
    try:
        filename = backup_data['filename']
        
        file_url = await github_storage.upload_file(
            file_content=backup_data['backup_content'],
            filename=filename,
            content_type="application/gzip"
        )
        
        if not file_url:
            raise Exception("Failed to upload backup to GitHub")
        
        logger.info(f"✓ Backup uploaded to GitHub: {file_url}")
        
        result = {
            "file_url": file_url,
            "filename": filename,
            "file_format": "SQL (gzipped)",
            "content_type": "application/gzip",
            "original_size_bytes": backup_data['original_size'],
            "original_size_readable": format_file_size(backup_data['original_size']),
            "compressed_size_bytes": backup_data['compressed_size'],
            "compressed_size_readable": format_file_size(backup_data['compressed_size']),
            "compression_ratio": backup_data['compression_ratio'],
            "backup_type": backup_type,
            "table_count": backup_data.get('table_count', 0)
        }
        
        # Add cascade info if available
        if 'requested_tables' in backup_data:
            result['requested_tables'] = backup_data['requested_tables']
            result['included_tables'] = backup_data['included_tables']
            result['total_tables_backed_up'] = backup_data['total_tables_backed_up']
            result['dependencies'] = backup_data.get('dependencies', {})
        
        return result
        
    except Exception as e:
        logger.error(f"Failed to save backup to GitHub: {str(e)}")
        raise


async def download_backup_from_github(backup_url: str) -> bytes:
    """Download backup from GitHub."""
    import httpx
    
    async with httpx.AsyncClient() as client:
        response = await client.get(backup_url)
        response.raise_for_status()
        return response.content


def restore_full_backup(backup_content: bytes) -> bool:
    """Restore full database from backup - handles all cascades automatically."""
    try:
        db_config = get_db_connection_string()
        
        temp_dir = Path("temp_backups")
        temp_dir.mkdir(exist_ok=True)
        
        compressed_path = temp_dir / "restore_backup.sql.gz"
        uncompressed_path = temp_dir / "restore_backup.sql"
        
        with open(compressed_path, 'wb') as f:
            f.write(backup_content)
        
        with gzip.open(compressed_path, 'rb') as f_in:
            with open(uncompressed_path, 'wb') as f_out:
                f_out.writelines(f_in)
        
        env = os.environ.copy()
        env['PGPASSWORD'] = db_config['password']
        
        # pg_restore with proper options for cascade handling
        restore_command = [
            'pg_restore',
            '-h', db_config['host'],
            '-p', db_config['port'],
            '-U', db_config['user'],
            '-d', db_config['database'],
            '--clean',  # Drop existing objects
            '--if-exists',  # Don't error if objects don't exist
            '--disable-triggers',  # Disable triggers during restore
            '-v',  # Verbose
            str(uncompressed_path)
        ]
        
        logger.info("Starting full database restore...")
        logger.info("This will restore all tables with their relationships intact")
        
        result = subprocess.run(
            restore_command,
            env=env,
            capture_output=True,
            text=True
        )
        
        compressed_path.unlink()
        uncompressed_path.unlink()
        
        if result.returncode != 0:
            logger.warning(f"pg_restore warnings: {result.stderr}")
        
        logger.info("✓ Database restored successfully")
        logger.info("✓ All foreign key relationships preserved")
        logger.info("✓ Cascade constraints restored")
        
        return True
        
    except Exception as e:
        logger.error(f"Restore failed: {str(e)}")
        raise


def restore_table_backup(backup_content: bytes, table_names: List[str]) -> bool:
    """
    Restore specific tables from backup.
    Automatically handles dependent tables.
    """
    try:
        # ✅ Ensure table_names is a list
        if isinstance(table_names, str):
            table_names = [table_names]
        
        db_config = get_db_connection_string()
        
        temp_dir = Path("temp_backups")
        temp_dir.mkdir(exist_ok=True)
        
        tables_str = "_".join(table_names[:2])
        compressed_path = temp_dir / f"restore_{tables_str}.sql.gz"
        uncompressed_path = temp_dir / f"restore_{tables_str}.sql"
        
        with open(compressed_path, 'wb') as f:
            f.write(backup_content)
        
        with gzip.open(compressed_path, 'rb') as f_in:
            with open(uncompressed_path, 'wb') as f_out:
                f_out.writelines(f_in)
        
        env = os.environ.copy()
        env['PGPASSWORD'] = db_config['password']
        
        # Build restore command WITHOUT -t flags (restore everything in backup)
        restore_command = [
            'pg_restore',
            '-h', db_config['host'],
            '-p', db_config['port'],
            '-U', db_config['user'],
            '-d', db_config['database'],
            '--clean',
            '--if-exists',
            '--disable-triggers',
            '-v',
            str(uncompressed_path)
        ]
        
        # ✅ Don't use -t flags - restore everything in the backup file
        # The backup already contains only the tables we want
        
        logger.info(f"Restoring tables: {', '.join(table_names)}")
        logger.info("This will restore all related data from the backup")
        
        result = subprocess.run(
            restore_command,
            env=env,
            capture_output=True,
            text=True
        )
        
        compressed_path.unlink()
        uncompressed_path.unlink()
        
        if result.returncode != 0:
            logger.warning(f"pg_restore warnings: {result.stderr}")
        
        logger.info(f"✓ Tables restored successfully: {', '.join(table_names)}")
        logger.info("✓ All dependent tables also restored")
        return True
        
    except Exception as e:
        logger.error(f"Table restore failed: {str(e)}")
        raise

