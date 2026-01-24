"""
Audio Storage Service - Manages persistent storage of recorded audio files
"""
import os
from datetime import datetime
from typing import Optional
import config


class AudioStorageService:
    """Service for storing and managing audio recordings"""
    
    def __init__(self):
        self.base_dir = config.AUDIO_RECORDINGS_DIR
        self._ensure_base_directory()
    
    def _ensure_base_directory(self):
        """Ensure the base recordings directory exists"""
        if not os.path.exists(self.base_dir):
            os.makedirs(self.base_dir, exist_ok=True)
    
    def _ensure_date_directory(self, date_str: str):
        """Ensure the date-specific directory exists"""
        date_dir = os.path.join(self.base_dir, date_str)
        if not os.path.exists(date_dir):
            os.makedirs(date_dir, exist_ok=True)
        return date_dir
    
    def save_recording(self, audio_bytes: bytes, audio_format: str = "mp3") -> str:
        """
        Save audio recording to persistent storage
        
        Args:
            audio_bytes: Raw audio data
            audio_format: Audio format (mp3, wav, etc.)
        
        Returns:
            Filepath of saved recording
        """
        # Generate timestamp and filename
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        timestamp_str = now.strftime("%Y%m%d_%H%M%S")
        filename = f"PM_{timestamp_str}.{audio_format}"
        
        # Ensure date directory exists
        date_dir = self._ensure_date_directory(date_str)
        
        # Full filepath
        filepath = os.path.join(date_dir, filename)
        
        # Save the file
        try:
            with open(filepath, "wb") as f:
                f.write(audio_bytes)
            print(f"Audio saved successfully: {filepath}")
            return filepath
        except Exception as e:
            print(f"Error saving audio file: {e}")
            raise
    
    def get_recording(self, filename: str) -> Optional[bytes]:
        """
        Retrieve a saved recording
        
        Args:
            filename: Name of the file or full path
        
        Returns:
            Audio bytes or None if not found
        """
        # If it's already a full path, use it
        if os.path.exists(filename):
            filepath = filename
        else:
            # Search in date directories
            filepath = None
            for root, dirs, files in os.walk(self.base_dir):
                if filename in files:
                    filepath = os.path.join(root, filename)
                    break
        
        if filepath and os.path.exists(filepath):
            try:
                with open(filepath, "rb") as f:
                    return f.read()
            except Exception as e:
                print(f"Error reading audio file: {e}")
                return None
        
        return None
    
    def get_file_info(self, filepath: str) -> dict:
        """
        Get metadata about a saved recording
        
        Args:
            filepath: Path to the audio file
        
        Returns:
            Dictionary with file metadata
        """
        if not os.path.exists(filepath):
            return {}
        
        stats = os.stat(filepath)
        
        return {
            "filepath": filepath,
            "filename": os.path.basename(filepath),
            "size_bytes": stats.st_size,
            "size_mb": round(stats.st_size / (1024 * 1024), 2),
            "created_timestamp": stats.st_ctime,
            "modified_timestamp": stats.st_mtime,
        }
    
    def cleanup_old_recordings(self, days_old: int = 30):
        """
        Remove recordings older than specified days
        
        Args:
            days_old: Remove files older than this many days
        
        Returns:
            Number of files deleted
        """
        from datetime import timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days_old)
        deleted_count = 0
        
        for root, dirs, files in os.walk(self.base_dir):
            for file in files:
                if file.endswith(('.mp3', '.wav', '.webm')):
                    filepath = os.path.join(root, file)
                    file_modified = datetime.fromtimestamp(os.path.getmtime(filepath))
                    
                    if file_modified < cutoff_date:
                        try:
                            os.remove(filepath)
                            deleted_count += 1
                            print(f"Deleted old recording: {filepath}")
                        except Exception as e:
                            print(f"Error deleting {filepath}: {e}")
        
        return deleted_count
    
    def list_recordings(self, limit: int = 100) -> list:
        """
        List all saved recordings
        
        Args:
            limit: Maximum number of recordings to return
        
        Returns:
            List of recording filepaths
        """
        recordings = []
        
        for root, dirs, files in os.walk(self.base_dir):
            for file in files:
                if file.endswith(('.mp3', '.wav', '.webm')):
                    filepath = os.path.join(root, file)
                    recordings.append(filepath)
                    
                    if len(recordings) >= limit:
                        return recordings
        
        # Sort by modification time (newest first)
        recordings.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        
        return recordings


# Global instance
audio_storage = AudioStorageService()


