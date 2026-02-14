from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Form, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.schemas.backup import TableEnum
from app.utils.backup import (
    get_all_table_names,
    get_table_info,
    create_full_backup,
    create_multi_table_backup,
    save_backup_to_github,
    download_backup_from_github,
    restore_full_backup,
    restore_table_backup
)
import logging

router = APIRouter()
logger = logging.getLogger(__name__)



@router.get("/backup/tables/list")
def list_all_tables(
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Get list of all tables from SQLAlchemy metadata."""
    try:
        table_names = get_all_table_names()
        
        return {
            "total_tables": len(table_names),
            "tables": table_names,
            "message": "Available tables for backup"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tables: {str(e)}"
        )


@router.get("/backup/tables/info")
def get_tables_info(
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Get detailed information about all tables."""
    try:
        tables_info = get_table_info()
        
        return {
            "total_tables": len(tables_info),
            "tables": tables_info
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get table info: {str(e)}"
        )


@router.post("/backup/full")
async def create_full_database_backup(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Create full database backup using pg_dump and save to GitHub."""
    try:
        backup_data = create_full_backup()
        file_info = await save_backup_to_github(backup_data, backup_type="full")
        
        return {
            "message": "Full database backup created successfully",
            **file_info,
            "storage_location": "GitHub Repository"
        }
        
    except Exception as e:
        logger.error(f"Backup failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Backup failed: {str(e)}"
        )


@router.post("/backup/tables/selected")
async def create_selected_tables_backup(
    tables: List[TableEnum] = Query(
        ..., 
        description="Select one or more tables from dropdown (multi-select enabled)"
    ),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """
    Create backup of selected tables using Enum dropdown.
    
    Features:
    - Multi-select dropdown with all available tables
    - Select single table or multiple tables at once
    - Tables are validated automatically via Enum
    """
    try:
        if not tables:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No tables selected. Please select at least one table."
            )
        
        # Convert Enum values to strings
        table_names = [table.value for table in tables]
        
        logger.info(f"Creating backup for tables: {table_names}")
        
        # Create backup
        backup_data = create_multi_table_backup(table_names)
        
        backup_type = "single_table" if len(table_names) == 1 else "multi_table"
        file_info = await save_backup_to_github(backup_data, backup_type=backup_type)
        
        return {
            "message": f"Backup created successfully for {len(table_names)} table(s)",
            "selected_tables": table_names,
            **file_info,
            "storage_location": "GitHub Repository"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Table backup failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Backup failed: {str(e)}"
        )



@router.post("/restore/full")
async def restore_full_database(
    backup_url: str = Form(..., description="GitHub backup file URL (.sql.gz)"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Restore full database from GitHub backup using pg_restore."""
    try:
        backup_content = await download_backup_from_github(backup_url)
        success = restore_full_backup(backup_content)
        
        if not success:
            raise Exception("Restore failed")
        
        return {
            "message": "Database restored successfully",
            "backup_url": backup_url,
            "status": "completed"
        }
        
    except Exception as e:
        logger.error(f"Restore failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Restore failed: {str(e)}"
        )


@router.post("/restore/tables/selected")
async def restore_selected_tables(
    backup_url: str = Form(..., description="GitHub backup file URL (.sql.gz)"),
    tables: List[TableEnum] = Query(
        ..., 
        description="Select one or more tables to restore from backup"
    ),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """
    Restore specific tables from GitHub backup.
    """
    try:
        if not tables:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No tables selected. Please select at least one table to restore."
            )
        
        # Validate backup URL
        if not backup_url or not backup_url.startswith(('http://', 'https://')):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid backup URL. Must be a valid GitHub raw URL starting with https://"
            )
        
        # Convert Enum values to strings
        table_names = [table.value for table in tables]
        
        logger.info(f"Restoring tables from backup: {table_names}")
        logger.info(f"Backup URL: {backup_url}")
        
        # Download backup from GitHub
        backup_content = await download_backup_from_github(backup_url)
        
        success = restore_table_backup(backup_content, table_names)
        
        if not success:
            raise Exception("Restore failed")
        
        return {
            "message": f"Restore completed for {len(table_names)} table(s)",
            "backup_url": backup_url,
            "selected_tables": table_names,
            "status": "completed"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Restore failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Restore failed: {str(e)}"
        )

