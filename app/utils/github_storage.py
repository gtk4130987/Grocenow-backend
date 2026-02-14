import base64
import requests
import logging
import uuid
import time
from typing import Optional
from fastapi import UploadFile
from app.core.config import settings


logger = logging.getLogger(__name__)


def generate_unique_filename(original_filename: str, entity_type: str = "file", entity_id: int = 0) -> str:
    """
    Generate unique filename for GitHub storage with timestamp.
    
    Example output: user_2_1731472158_a3b4c5d6.jpg
    """
    extension = original_filename.split(".")[-1] if "." in original_filename else "jpg"
    unique_id = str(uuid.uuid4())[:8]
    timestamp = int(time.time())
    return f"{entity_type}_{entity_id}_{timestamp}_{unique_id}.{extension}"


async def upload_image_to_github(file: UploadFile, folder: str, filename: str) -> Optional[str]:
    """
    Upload image to GitHub and return URL.
    
    Args:
        file: UploadFile object from FastAPI
        folder: Subfolder within products/images/ (e.g., "users", "products")
        filename: Generated unique filename
    
    Returns:
        Full GitHub raw URL or None if failed
    """
    try:
        content = await file.read()
        url = github_storage.upload_image(content, filename, folder)
        return url
    except Exception as e:
        logger.error(f"Error uploading image: {e}")
        return None


class GitHubStorage:
    """Upload and manage files (images, backups, etc.) on GitHub repository."""
    
    def __init__(self):
        # GitHub Configuration
        self.token = getattr(settings, 'GITHUB_TOKEN', None)
        self.repo_owner = getattr(settings, 'GITHUB_REPO_OWNER', None)
        self.repo_name = getattr(settings, 'GITHUB_REPO_NAME', None)
        self.branch = getattr(settings, 'GITHUB_BRANCH', 'main')
        
        # Base path for images - all images go under this
        self.image_base_path = "products/images"
        
        if not all([self.token, self.repo_owner, self.repo_name]):
            logger.warning("GitHub storage not configured. Files will not be uploaded.")
            self.enabled = False
        else:
            self.enabled = True
            logger.info(f"GitHub storage enabled: {self.repo_owner}/{self.repo_name}")
    
    def _construct_file_path(self, filename: str, subfolder: str = "") -> str:
        """
        Construct full file path in repository.
        
        Args:
            filename: Name of the file
            subfolder: Optional subfolder (without leading/trailing slashes)
        
        Returns:
            Full path like "products/images/users/file.jpg"
        """
        if subfolder:
            # Remove leading/trailing slashes for consistency
            subfolder = subfolder.strip("/")
            return f"{self.image_base_path}/{subfolder}/{filename}"
        return f"{self.image_base_path}/{filename}"
    
    def _construct_raw_url(self, file_path: str, cache_bust: bool = True) -> str:
        """
        Construct GitHub raw content URL.
        
        Args:
            file_path: Full path in repository
            cache_bust: Add timestamp to avoid CDN caching
        
        Returns:
            Full raw.githubusercontent.com URL
        """
        base_url = f"https://raw.githubusercontent.com/{self.repo_owner}/{self.repo_name}/{self.branch}/{file_path}"
        
        if cache_bust:
            timestamp = int(time.time())
            return f"{base_url}?v={timestamp}"
        return base_url
    
    def _extract_path_from_url(self, url: str) -> str:
        """
        Extract file path from GitHub raw URL.
        
        Args:
            url: Full GitHub raw URL or just the path
        
        Returns:
            File path in repository (e.g., "products/images/users/file.jpg")
        """
        if url.startswith("http"):
            # Extract path from URL
            parts = url.split(f"/{self.branch}/")
            if len(parts) == 2:
                # Remove query parameters if present
                path = parts[1].split("?")[0]
                return path
        return url
    
    def upload_image(self, file_content: bytes, file_name: str, folder: str = "") -> Optional[str]:
        """
        Upload image to GitHub repository.
        
        Args:
            file_content: Binary content of the image
            file_name: Unique filename (use generate_unique_filename())
            folder: Subfolder within products/images/ 
                   Examples: "users", "products", "categories"
        
        Returns:
            Full GitHub raw URL with cache-busting or None if failed
        """
        if not self.enabled:
            logger.warning("GitHub storage disabled. Image not uploaded.")
            return None
        
        try:
            # Construct full file path
            file_path = self._construct_file_path(file_name, folder)
            logger.info(f"Uploading to GitHub: {file_path}")
            
            # Encode content to base64
            content_base64 = base64.b64encode(file_content).decode('utf-8')
            
            # GitHub API URL
            api_url = f"https://api.github.com/repos/{self.repo_owner}/{self.repo_name}/contents/{file_path}"
            
            # Prepare request
            headers = {
                "Authorization": f"token {self.token}",
                "Accept": "application/vnd.github.v3+json"
            }
            
            data = {
                "message": f"Upload {file_name}",
                "content": content_base64,
                "branch": self.branch
            }
            
            # Upload to GitHub
            response = requests.put(api_url, headers=headers, json=data)
            
            if response.status_code in [201, 200]:
                # Construct raw URL with cache-busting
                raw_url = self._construct_raw_url(file_path, cache_bust=True)
                logger.info(f"✓ Image uploaded to GitHub: {raw_url}")
                return raw_url
            else:
                logger.error(f"✗ GitHub upload failed: {response.status_code} - {response.text}")
                return None
        
        except Exception as e:
            logger.error(f"✗ Error uploading to GitHub: {str(e)}")
            return None
    
    def delete_file(self, file_path_or_url: str) -> bool:
        """
        Delete file from GitHub repository.
        
        Args:
            file_path_or_url: Full GitHub raw URL or repository path
        
        Returns:
            True if deleted successfully, False otherwise
        """
        if not self.enabled:
            logger.warning("GitHub storage disabled. File not deleted.")
            return False
        
        try:
            # Extract clean path from URL
            file_path = self._extract_path_from_url(file_path_or_url)
            logger.info(f"Deleting from GitHub: {file_path}")
            
            # GitHub API URL
            api_url = f"https://api.github.com/repos/{self.repo_owner}/{self.repo_name}/contents/{file_path}"
            
            # Get file SHA (required for deletion)
            headers = {
                "Authorization": f"token {self.token}",
                "Accept": "application/vnd.github.v3+json"
            }
            
            response = requests.get(api_url, headers=headers)
            
            if response.status_code != 200:
                logger.error(f"✗ Failed to get file SHA: {response.status_code}")
                return False
            
            sha = response.json().get("sha")
            
            # Delete file
            data = {
                "message": f"Delete {file_path.split('/')[-1]}",
                "sha": sha,
                "branch": self.branch
            }
            
            delete_response = requests.delete(api_url, headers=headers, json=data)
            
            if delete_response.status_code == 200:
                logger.info(f"✓ File deleted from GitHub: {file_path}")
                return True
            else:
                logger.error(f"✗ GitHub delete failed: {delete_response.status_code}")
                return False
        
        except Exception as e:
            logger.error(f"✗ Error deleting from GitHub: {str(e)}")
            return False
    
    def delete_image(self, file_path_or_url: str) -> bool:
        """Alias for delete_file for backward compatibility."""
        return self.delete_file(file_path_or_url)
    
    async def upload_file(self, file_content: bytes, filename: str, subfolder: str = "", content_type: str = "application/octet-stream") -> Optional[str]:
        """
        Upload any file to GitHub repository (for backups, exports, etc.).
        
        Args:
            file_content: Binary content of the file
            filename: Name of the file
            subfolder: Full subfolder path (e.g., "backups/2025-11")
            content_type: MIME type of the file
        
        Returns:
            Full GitHub raw URL or None if failed
        """
        if not self.enabled:
            logger.warning("GitHub storage disabled. File not uploaded.")
            return None
        
        try:
            # Construct file path (no base_path for non-image files)
            if subfolder:
                file_path = f"{subfolder}/{filename}"
            else:
                file_path = filename
            
            logger.info(f"Uploading file to GitHub: {file_path}")
            
            # Encode content to base64
            content_base64 = base64.b64encode(file_content).decode('utf-8')
            
            # GitHub API URL
            api_url = f"https://api.github.com/repos/{self.repo_owner}/{self.repo_name}/contents/{file_path}"
            
            # Prepare request
            headers = {
                "Authorization": f"token {self.token}",
                "Accept": "application/vnd.github.v3+json"
            }
            
            data = {
                "message": f"Upload {filename}",
                "content": content_base64,
                "branch": self.branch
            }
            
            # Upload to GitHub
            response = requests.put(api_url, headers=headers, json=data)
            
            if response.status_code in [201, 200]:
                # Get raw content URL (no cache-busting for backup files)
                raw_url = f"https://raw.githubusercontent.com/{self.repo_owner}/{self.repo_name}/{self.branch}/{file_path}"
                logger.info(f"✓ File uploaded to GitHub: {raw_url}")
                return raw_url
            else:
                logger.error(f"✗ GitHub upload failed: {response.status_code} - {response.text}")
                return None
        
        except Exception as e:
            logger.error(f"✗ Error uploading to GitHub: {str(e)}")
            return None


# Global instance
github_storage = GitHubStorage()
