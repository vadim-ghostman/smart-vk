from typing import Any, Dict, List, Optional
from uuid import UUID
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import BaseCRUD
from app.models.audio import CandidateSessionTranscript, AIEvaluationSuggestion
from app.schemas.audio import (
    CandidateSessionTranscriptCreate,
    CandidateSessionTranscriptUpdate,
    AIEvaluationSuggestionCreate
)


class CRUDCandidateSessionTranscript(BaseCRUD[CandidateSessionTranscript]):
    async def get_by_candidate(
        self, 
        db: AsyncSession, 
        candidate_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[CandidateSessionTranscript]:
        """Get all transcripts for a candidate"""
        result = await db.execute(
            select(CandidateSessionTranscript)
            .where(CandidateSessionTranscript.candidate_id == candidate_id)
            .order_by(CandidateSessionTranscript.started_at.desc())
            .offset(skip)
            .limit(limit)
            .options(
                selectinload(CandidateSessionTranscript.candidate),
                selectinload(CandidateSessionTranscript.vk),
                selectinload(CandidateSessionTranscript.commission_member)
            )
        )
        return result.scalars().all()

    async def get_by_vk(
        self, 
        db: AsyncSession, 
        vk_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[CandidateSessionTranscript]:
        """Get all transcripts for a VK"""
        result = await db.execute(
            select(CandidateSessionTranscript)
            .where(CandidateSessionTranscript.vk_id == vk_id)
            .order_by(CandidateSessionTranscript.started_at.desc())
            .offset(skip)
            .limit(limit)
            .options(
                selectinload(CandidateSessionTranscript.candidate),
                selectinload(CandidateSessionTranscript.vk),
                selectinload(CandidateSessionTranscript.commission_member)
            )
        )
        return result.scalars().all()

    async def get_by_commission_member(
        self, 
        db: AsyncSession, 
        commission_member_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[CandidateSessionTranscript]:
        """Get all transcripts created by a commission member"""
        result = await db.execute(
            select(CandidateSessionTranscript)
            .where(CandidateSessionTranscript.commission_member_id == commission_member_id)
            .order_by(CandidateSessionTranscript.started_at.desc())
            .offset(skip)
            .limit(limit)
            .options(
                selectinload(CandidateSessionTranscript.candidate),
                selectinload(CandidateSessionTranscript.vk),
                selectinload(CandidateSessionTranscript.commission_member)
            )
        )
        return result.scalars().all()

    async def get_active_sessions(
        self, 
        db: AsyncSession,
        vk_id: Optional[UUID] = None
    ) -> List[CandidateSessionTranscript]:
        """Get all currently active (not ended) sessions"""
        query = select(CandidateSessionTranscript).where(
            CandidateSessionTranscript.ended_at.is_(None)
        )
        
        if vk_id:
            query = query.where(CandidateSessionTranscript.vk_id == vk_id)
        
        result = await db.execute(
            query.options(
                selectinload(CandidateSessionTranscript.candidate),
                selectinload(CandidateSessionTranscript.vk),
                selectinload(CandidateSessionTranscript.commission_member)
            )
        )
        return result.scalars().all()

    async def get_with_suggestions(
        self, 
        db: AsyncSession, 
        transcript_id: UUID
    ) -> Optional[CandidateSessionTranscript]:
        """Get transcript with AI suggestions loaded"""
        result = await db.execute(
            select(CandidateSessionTranscript)
            .where(CandidateSessionTranscript.id == transcript_id)
            .options(
                selectinload(CandidateSessionTranscript.candidate),
                selectinload(CandidateSessionTranscript.vk),
                selectinload(CandidateSessionTranscript.commission_member),
                selectinload(CandidateSessionTranscript.ai_suggestions).selectinload(
                    AIEvaluationSuggestion.criterion
                )
            )
        )
        return result.scalar_one_or_none()


class CRUDAIEvaluationSuggestion(BaseCRUD[AIEvaluationSuggestion]):
    async def get_by_transcript(
        self, 
        db: AsyncSession, 
        transcript_id: UUID
    ) -> List[AIEvaluationSuggestion]:
        """Get all AI suggestions for a transcript"""
        result = await db.execute(
            select(AIEvaluationSuggestion)
            .where(AIEvaluationSuggestion.transcript_id == transcript_id)
            .order_by(AIEvaluationSuggestion.criterion_id)
            .options(
                selectinload(AIEvaluationSuggestion.criterion),
                selectinload(AIEvaluationSuggestion.transcript)
            )
        )
        return result.scalars().all()

    async def get_by_candidate(
        self, 
        db: AsyncSession, 
        candidate_id: UUID
    ) -> List[AIEvaluationSuggestion]:
        """Get all AI suggestions for a candidate across all their transcripts"""
        result = await db.execute(
            select(AIEvaluationSuggestion)
            .join(CandidateSessionTranscript)
            .where(CandidateSessionTranscript.candidate_id == candidate_id)
            .order_by(
                CandidateSessionTranscript.started_at.desc(),
                AIEvaluationSuggestion.criterion_id
            )
            .options(
                selectinload(AIEvaluationSuggestion.criterion),
                selectinload(AIEvaluationSuggestion.transcript)
            )
        )
        return result.scalars().all()

    async def get_by_vk(
        self, 
        db: AsyncSession, 
        vk_id: UUID
    ) -> List[AIEvaluationSuggestion]:
        """Get all AI suggestions for a VK"""
        result = await db.execute(
            select(AIEvaluationSuggestion)
            .join(CandidateSessionTranscript)
            .where(CandidateSessionTranscript.vk_id == vk_id)
            .order_by(
                CandidateSessionTranscript.started_at.desc(),
                AIEvaluationSuggestion.criterion_id
            )
            .options(
                selectinload(AIEvaluationSuggestion.criterion),
                selectinload(AIEvaluationSuggestion.transcript)
            )
        )
        return result.scalars().all()

    async def get_by_criterion(
        self, 
        db: AsyncSession, 
        criterion_id: UUID
    ) -> List[AIEvaluationSuggestion]:
        """Get all suggestions for a specific criterion across all transcripts"""
        result = await db.execute(
            select(AIEvaluationSuggestion)
            .where(AIEvaluationSuggestion.criterion_id == criterion_id)
            .order_by(AIEvaluationSuggestion.created_at.desc())
            .options(
                selectinload(AIEvaluationSuggestion.criterion),
                selectinload(AIEvaluationSuggestion.transcript).selectinload(
                    CandidateSessionTranscript.candidate
                )
            )
        )
        return result.scalars().all()

    async def get_suggestions_summary(
        self, 
        db: AsyncSession, 
        vk_id: UUID
    ) -> Dict[UUID, Dict[str, Any]]:
        """
        Get summary of AI suggestions grouped by candidate for a VK
        Returns dict with candidate_id as key and aggregated scores as value
        """
        result = await db.execute(
            select(
                CandidateSessionTranscript.candidate_id,
                AIEvaluationSuggestion.criterion_id,
                AIEvaluationSuggestion.suggested_score
            )
            .join(CandidateSessionTranscript)
            .where(CandidateSessionTranscript.vk_id == vk_id)
        )
        
        # Group by candidate and aggregate scores
        summary = {}
        for candidate_id, criterion_id, score in result:
            if candidate_id not in summary:
                summary[candidate_id] = {
                    "total_score": 0,
                    "criteria_count": 0,
                    "average_score": 0,
                    "criterion_scores": {}
                }
            
            summary[candidate_id]["criterion_scores"][criterion_id] = score
            summary[candidate_id]["total_score"] += score
            summary[candidate_id]["criteria_count"] += 1
        
        # Calculate averages
        for candidate_data in summary.values():
            if candidate_data["criteria_count"] > 0:
                candidate_data["average_score"] = (
                    candidate_data["total_score"] / candidate_data["criteria_count"]
                )
        
        return summary

    async def delete_by_transcript(
        self, 
        db: AsyncSession, 
        transcript_id: UUID
    ) -> int:
        """Delete all suggestions for a transcript"""
        from sqlalchemy import delete
        
        result = await db.execute(
            delete(AIEvaluationSuggestion)
            .where(AIEvaluationSuggestion.transcript_id == transcript_id)
        )
        await db.commit()
        return result.rowcount


# Create CRUD instances
candidate_session_transcript_crud = CRUDCandidateSessionTranscript(CandidateSessionTranscript)
ai_evaluation_suggestion_crud = CRUDAIEvaluationSuggestion(AIEvaluationSuggestion)
