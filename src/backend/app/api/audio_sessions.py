import json
import asyncio
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.utils.auth import get_current_user, require_any_role
from app.models.iam import UserAccount
from app.schemas.audio import (
    CandidateSessionTranscriptCreate,
    CandidateSessionTranscriptUpdate,
    CandidateSessionTranscriptResponse,
    TranscriptionRequest,
    TranscriptionResponse,
    AIAnalysisRequest,
    AIAnalysisResponse,
    SessionSummary,
    AudioStreamMessage
)
from app.crud.audio import candidate_session_transcript_crud, ai_evaluation_suggestion_crud
from app.crud.person import candidate_crud
from app.crud.organization import vk_crud
from app.utils.audio import AudioBuffer, audio_file_manager, whisper_transcriber
from app.utils.ai_analysis import ai_analysis_engine

router = APIRouter(prefix="/audio", tags=["Audio Sessions"])


class AudioSessionManager:
    """Manages active audio sessions and WebSocket connections"""
    
    def __init__(self):
        self.active_sessions: dict[UUID, dict] = {}
        self.audio_buffers: dict[UUID, AudioBuffer] = {}
    
    def start_session(self, session_id: UUID, websocket: WebSocket, user_id: UUID):
        """Start a new audio session"""
        self.active_sessions[session_id] = {
            "websocket": websocket,
            "user_id": user_id,
            "started_at": datetime.utcnow()
        }
        self.audio_buffers[session_id] = AudioBuffer()
    
    def end_session(self, session_id: UUID):
        """End an audio session"""
        self.active_sessions.pop(session_id, None)
        self.audio_buffers.pop(session_id, None)
    
    def get_session(self, session_id: UUID) -> Optional[dict]:
        """Get session info"""
        return self.active_sessions.get(session_id)
    
    def add_audio_chunk(self, session_id: UUID, chunk: bytes):
        """Add audio chunk to session buffer"""
        if session_id in self.audio_buffers:
            self.audio_buffers[session_id].add_chunk(chunk)
    
    def get_audio_data(self, session_id: UUID) -> Optional[bytes]:
        """Get all audio data for session"""
        buffer = self.audio_buffers.get(session_id)
        return buffer.get_audio_data() if buffer else None


# Global session manager
session_manager = AudioSessionManager()


@router.websocket("/stream/{vk_id}/{candidate_id}")
async def audio_stream(
    websocket: WebSocket,
    vk_id: UUID,
    candidate_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    WebSocket endpoint for real-time audio streaming
    
    Message format:
    - start_session: {"type": "start_session", "session_id": "uuid"}
    - audio_chunk: {"type": "audio_chunk", "data": base64_encoded_audio}
    - end_session: {"type": "end_session", "session_id": "uuid"}
    """
    await websocket.accept()
    
    session_id = None
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                msg_type = message.get("type")
                
                if msg_type == "start_session":
                    # Create new session in database
                    # Note: In real implementation, you'd extract user from WebSocket auth
                    session_data = CandidateSessionTranscriptCreate(
                        vk_id=vk_id,
                        candidate_id=candidate_id,
                        commission_member_id=UUID("00000000-0000-0000-0000-000000000000"),  # Placeholder
                        started_at=datetime.utcnow()
                    )
                    
                    session = await candidate_session_transcript_crud.create(db, session_data.model_dump())
                    session_id = session.id
                    
                    # Start session in manager
                    session_manager.start_session(
                        session_id, 
                        websocket, 
                        session_data.commission_member_id
                    )
                    
                    await websocket.send_text(json.dumps({
                        "type": "session_started",
                        "session_id": str(session_id)
                    }))
                
                elif msg_type == "audio_chunk" and session_id:
                    # Handle audio chunk
                    import base64
                    audio_data = base64.b64decode(message.get("data", ""))
                    session_manager.add_audio_chunk(session_id, audio_data)
                    
                    # Send acknowledgment
                    await websocket.send_text(json.dumps({
                        "type": "chunk_received",
                        "size": len(audio_data)
                    }))
                
                elif msg_type == "end_session" and session_id:
                    # End session and save audio
                    audio_data = session_manager.get_audio_data(session_id)
                    
                    if audio_data:
                        # Save audio file
                        file_path = await audio_file_manager.save_audio(session_id, audio_data)
                        
                        # Update session in database
                        update_data = CandidateSessionTranscriptUpdate(
                            ended_at=datetime.utcnow(),
                            audio_file_path=file_path,
                            duration_seconds=int((datetime.utcnow() - session_manager.active_sessions[session_id]["started_at"]).total_seconds())
                        )
                        
                        await candidate_session_transcript_crud.update(db, session_id, update_data.model_dump(exclude_unset=True))
                    
                    # Clean up
                    session_manager.end_session(session_id)
                    
                    await websocket.send_text(json.dumps({
                        "type": "session_ended",
                        "session_id": str(session_id)
                    }))
                    
                    break
                    
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": "Invalid JSON format"
                }))
            except Exception as e:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": str(e)
                }))
                
    except WebSocketDisconnect:
        # Clean up on disconnect
        if session_id:
            session_manager.end_session(session_id)


@router.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe_session(
    request: TranscriptionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["commission", "admin"]))
):
    """Transcribe audio session using Whisper API"""
    
    # Check if session exists
    session = await candidate_session_transcript_crud.get(db, request.session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    try:
        start_time = datetime.utcnow()
        
        # Transcribe audio
        transcript_text, confidence = await whisper_transcriber.transcribe_session(
            request.session_id,
            db,
            language=request.language
        )
        
        processing_time = (datetime.utcnow() - start_time).total_seconds()
        
        return TranscriptionResponse(
            session_id=request.session_id,
            transcript_text=transcript_text,
            confidence=confidence,
            processing_time_seconds=processing_time
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Transcription failed: {str(e)}"
        )


@router.post("/analyze", response_model=AIAnalysisResponse)
async def analyze_transcript(
    request: AIAnalysisRequest,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["commission", "admin"]))
):
    """Analyze transcript using AI and generate evaluation suggestions"""
    
    try:
        start_time = datetime.utcnow()
        
        # Generate AI analysis
        suggestions = await ai_analysis_engine.analyze_transcript(
            request.transcript_id,
            db,
            request.criteria_ids
        )
        
        processing_time = (datetime.utcnow() - start_time).total_seconds()
        
        return AIAnalysisResponse(
            transcript_id=request.transcript_id,
            suggestions=suggestions,
            processing_time_seconds=processing_time
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI analysis failed: {str(e)}"
        )


@router.get("/sessions", response_model=List[CandidateSessionTranscriptResponse])
async def list_sessions(
    vk_id: Optional[UUID] = None,
    candidate_id: Optional[UUID] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user)
):
    """List audio sessions with optional filtering"""
    
    if candidate_id:
        sessions = await candidate_session_transcript_crud.get_by_candidate(
            db, candidate_id, skip=skip, limit=limit
        )
    elif vk_id:
        sessions = await candidate_session_transcript_crud.get_by_vk(
            db, vk_id, skip=skip, limit=limit
        )
    else:
        # Check if user can see all sessions
        user_roles = [ur.role.name for ur in current_user.roles]
        if "admin" not in user_roles:
            # Show only sessions created by this user
            sessions = await candidate_session_transcript_crud.get_by_commission_member(
                db, current_user.id, skip=skip, limit=limit
            )
        else:
            sessions = await candidate_session_transcript_crud.get_all(db, skip=skip, limit=limit)
    
    return sessions


@router.get("/sessions/active", response_model=List[CandidateSessionTranscriptResponse])
async def list_active_sessions(
    vk_id: Optional[UUID] = None,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user)
):
    """List currently active (ongoing) sessions"""
    
    sessions = await candidate_session_transcript_crud.get_active_sessions(db, vk_id)
    return sessions


@router.get("/sessions/{session_id}", response_model=CandidateSessionTranscriptResponse)
async def get_session(
    session_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user)
):
    """Get specific audio session"""
    
    session = await candidate_session_transcript_crud.get(db, session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    return session


@router.get("/sessions/{session_id}/summary", response_model=SessionSummary)
async def get_session_summary(
    session_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user)
):
    """Get comprehensive session summary with AI analysis"""
    
    # Get session with all related data
    session = await candidate_session_transcript_crud.get_with_suggestions(db, session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    # Get AI suggestions
    suggestions = await ai_evaluation_suggestion_crud.get_by_transcript(db, session_id)
    
    # Calculate total suggested score
    total_suggested_score = sum(s.suggested_score for s in suggestions) if suggestions else None
    
    return SessionSummary(
        transcript=session,
        candidate_name=f"{session.candidate.person.first_name} {session.candidate.person.last_name}",
        vk_name=session.vk.title,
        commission_member_name=f"{session.commission_member.first_name} {session.commission_member.last_name}",
        ai_suggestions=suggestions,
        total_suggested_score=total_suggested_score
    )


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    session_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin"]))
):
    """Delete audio session and associated files"""
    
    session = await candidate_session_transcript_crud.get(db, session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    # Delete audio file if exists
    if session.audio_file_path:
        await audio_file_manager.delete_audio(session_id)
    
    # Delete AI suggestions
    await ai_evaluation_suggestion_crud.delete_by_transcript(db, session_id)
    
    # Delete session record
    await candidate_session_transcript_crud.remove(db, session_id)
