"""SharePoint client for downloading documents"""

import os
import mimetypes
from pathlib import Path
from typing import List
from office365.runtime.auth.client_credential import ClientCredential
from office365.sharepoint.client_context import ClientContext
from office365.sharepoint.files.file import File

from app.core.config import settings


class SharePointClient:
    """Client for interacting with SharePoint"""

    def __init__(self):
        self.site_url = settings.sharepoint_site_url
        self.client_id = settings.sharepoint_client_id
        self.client_secret = settings.sharepoint_client_secret
        self.tenant_id = settings.sharepoint_tenant_id
        self._ctx = None

    def _get_context(self) -> ClientContext:
        """Get or create SharePoint client context"""
        if not self._ctx:
            credentials = ClientCredential(self.client_id, self.client_secret)
            self._ctx = ClientContext(self.site_url).with_credentials(credentials)
        return self._ctx

    def list_files_in_folder(self, folder_path: str) -> List[dict]:
        """
        List all files in a SharePoint folder
        
        Args:
            folder_path: Path to the folder in SharePoint (e.g., "Shared Documents/John Doe")
            
        Returns:
            List of file information dictionaries
        """
        ctx = self._get_context()
        
        try:
            # Get the folder
            folder = ctx.web.get_folder_by_server_relative_url(folder_path)
            files = folder.files
            ctx.load(files)
            ctx.execute_query()
            
            file_list = []
            for file in files:
                file_list.append({
                    "name": file.properties["Name"],
                    "server_relative_url": file.properties["ServerRelativeUrl"],
                    "length": file.properties.get("Length", 0),
                    "time_created": file.properties.get("TimeCreated"),
                    "time_last_modified": file.properties.get("TimeLastModified"),
                })
            
            return file_list
        except Exception as e:
            raise Exception(f"Failed to list files in folder {folder_path}: {str(e)}")

    def download_file(self, server_relative_url: str, local_path: str) -> dict:
        """
        Download a file from SharePoint to local storage
        
        Args:
            server_relative_url: Server relative URL of the file in SharePoint
            local_path: Local path where to save the file
            
        Returns:
            Dictionary with file information
        """
        ctx = self._get_context()
        
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            
            # Download the file
            with open(local_path, "wb") as local_file:
                file = ctx.web.get_file_by_server_relative_url(server_relative_url)
                file.download(local_file)
                ctx.execute_query()
            
            # Get file info
            file_size = os.path.getsize(local_path)
            file_name = os.path.basename(local_path)
            mime_type, _ = mimetypes.guess_type(file_name)
            
            return {
                "file_name": file_name,
                "local_path": local_path,
                "size_bytes": file_size,
                "mime_type": mime_type or "application/octet-stream",
                "sharepoint_url": server_relative_url,
            }
        except Exception as e:
            raise Exception(f"Failed to download file {server_relative_url}: {str(e)}")

    def download_folder(self, folder_path: str, local_base_path: str, person_folder_name: str) -> List[dict]:
        """
        Download all files from a SharePoint folder
        
        Args:
            folder_path: Path to the folder in SharePoint
            local_base_path: Base path for local storage
            person_folder_name: Folder name for the person (e.g., "John_Doe")
            
        Returns:
            List of downloaded file information
        """
        files = self.list_files_in_folder(folder_path)
        downloaded_files = []
        
        for file_info in files:
            # Create local path
            person_dir = os.path.join(local_base_path, person_folder_name)
            local_path = os.path.join(person_dir, file_info["name"])
            
            # Download the file
            download_info = self.download_file(file_info["server_relative_url"], local_path)
            
            # Calculate relative path from storage base
            relative_path = os.path.relpath(local_path, settings.storage_base_path)
            download_info["relative_path"] = relative_path
            
            downloaded_files.append(download_info)
        
        return downloaded_files


sharepoint_client = SharePointClient()

