import os
import io
import asyncio
from pathlib import Path
from typing import BinaryIO, Optional
from uuid import UUID
import tempfile

import openai
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.audio import CandidateSessionTranscript
from app.crud.audio import candidate_session_transcript_crud


class AudioBuffer:
    """Buffer for accumulating audio chunks during streaming"""
    
    def __init__(self):
        self.buffer = io.BytesIO()
        self.total_size = 0
    
    def add_chunk(self, chunk: bytes) -> None:
        """Add audio chunk to buffer"""
        self.buffer.write(chunk)
        self.total_size += len(chunk)
    
    def get_audio_data(self) -> bytes:
        """Get all buffered audio data"""
        self.buffer.seek(0)
        return self.buffer.read()
    
    def clear(self) -> None:
        """Clear the buffer"""
        self.buffer.seek(0)
        self.buffer.truncate(0)
        self.total_size = 0
    
    def __len__(self) -> int:
        return self.total_size


class AudioFileManager:
    """Manages audio file storage and retrieval"""
    
    def __init__(self):
        self.storage_path = Path(settings.audio_storage_path)
        # Ensure storage directory exists
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def _get_file_path(self, session_id: UUID, extension: str = "webm") -> Path:
        """Get file path for a session audio file"""
        return self.storage_path / f"{session_id}.{extension}"
    
    async def save_audio(self, session_id: UUID, audio_data: bytes, 
                        extension: str = "webm") -> str:
        """Save audio data to file and return file path"""
        file_path = self._get_file_path(session_id, extension)
        
        # Write audio data to file asynchronously
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self._write_file, file_path, audio_data)
        
        return str(file_path)
    
    def _write_file(self, file_path: Path, audio_data: bytes) -> None:
        """Synchronous file write (to be run in executor)"""
        with open(file_path, 'wb') as f:
            f.write(audio_data)
    
    async def get_audio(self, session_id: UUID, extension: str = "webm") -> Optional[bytes]:
        """Retrieve audio data from file"""
        file_path = self._get_file_path(session_id, extension)
        
        if not file_path.exists():
            return None
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._read_file, file_path)
    
    def _read_file(self, file_path: Path) -> bytes:
        """Synchronous file read (to be run in executor)"""
        with open(file_path, 'rb') as f:
            return f.read()
    
    async def delete_audio(self, session_id: UUID, extension: str = "webm") -> bool:
        """Delete audio file"""
        file_path = self._get_file_path(session_id, extension)
        
        if file_path.exists():
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, os.unlink, file_path)
            return True
        return False


class WhisperTranscriber:
    """Handles audio transcription using OpenAI Whisper"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        self.file_manager = AudioFileManager()
    
    async def transcribe_session(
        self, 
        session_id: UUID, 
        db: AsyncSession,
        language: Optional[str] = None,
        prompt: Optional[str] = None
    ) -> tuple[str, Optional[float]]:
        """
        Transcribe audio session using Whisper API
        
        Args:
            session_id: ID of the candidate session
            db: Database session
            language: Optional language code (e.g., 'en', 'sk', 'cs')
            prompt: Optional prompt to guide transcription
        
        Returns:
            tuple of (transcript_text, confidence_score)
        """
        # Get audio data
        audio_data = await self.file_manager.get_audio(session_id)
        if not audio_data:
            raise ValueError(f"No audio file found for session {session_id}")
        
        # Create temporary file for Whisper API
        with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as temp_file:
            temp_file.write(audio_data)
            temp_file_path = temp_file.name
        
        try:
            # Transcribe using OpenAI Whisper
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None, 
                self._transcribe_file, 
                temp_file_path, 
                language, 
                prompt
            )
            
            transcript_text = result.text
            # Note: Whisper API doesn't provide confidence scores
            confidence = None
            
            # Update database with transcript
            await candidate_session_transcript_crud.update(
                db, 
                session_id, 
                {"transcript_text": transcript_text}
            )
            
            return transcript_text, confidence
            
        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)
    
    def _transcribe_file(
        self, 
        file_path: str, 
        language: Optional[str] = None,
        prompt: Optional[str] = None
    ) -> object:
        """Synchronous transcription (to be run in executor)"""
        with open(file_path, 'rb') as audio_file:
            kwargs = {
                "file": audio_file,
                "model": "whisper-1",
                "response_format": "text"
            }
            
            if language:
                kwargs["language"] = language
            
            if prompt:
                kwargs["prompt"] = prompt
            
            return self.client.audio.transcriptions.create(**kwargs)
    
    async def transcribe_audio_data(
        self,
        audio_data: bytes,
        language: Optional[str] = None,
        prompt: Optional[str] = None
    ) -> str:
        """
        Transcribe audio data directly (for real-time chunks)
        
        Args:
            audio_data: Raw audio bytes
            language: Optional language code
            prompt: Optional prompt
        
        Returns:
            Transcript text
        """
        # Create temporary file
        with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as temp_file:
            temp_file.write(audio_data)
            temp_file_path = temp_file.name
        
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self._transcribe_file,
                temp_file_path,
                language,
                prompt
            )
            return result.text
        finally:
            os.unlink(temp_file_path)


# Global instances
audio_file_manager = AudioFileManager()
whisper_transcriber = WhisperTranscriber()
