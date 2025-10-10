import json
import asyncio
from typing import List, Dict, Any
from uuid import UUID

import openai
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.eval import VKEvaluationCriterion
from app.models.audio import CandidateSessionTranscript, AIEvaluationSuggestion
from app.crud.evaluation import vk_evaluation_criterion_crud
from app.crud.audio import ai_evaluation_suggestion_crud


class AIAnalysisEngine:
    """Handles AI analysis of candidate transcripts using GPT-4"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        self.model = "gpt-4-1106-preview"  # GPT-4 Turbo with JSON mode
    
    async def analyze_transcript(
        self,
        transcript_id: UUID,
        db: AsyncSession,
        criteria_ids: List[UUID] = None
    ) -> List[AIEvaluationSuggestion]:
        """
        Analyze candidate transcript against evaluation criteria
        
        Args:
            transcript_id: ID of the transcript to analyze
            db: Database session
            criteria_ids: Optional list of specific criteria to analyze
        
        Returns:
            List of AI evaluation suggestions
        """
        # Get transcript
        transcript = await db.get(CandidateSessionTranscript, transcript_id)
        if not transcript or not transcript.transcript_text:
            raise ValueError(f"Transcript {transcript_id} not found or empty")
        
        # Get evaluation criteria
        if criteria_ids:
            criteria = []
            for crit_id in criteria_ids:
                criterion = await db.get(VKEvaluationCriterion, crit_id)
                if criterion:
                    criteria.append(criterion)
        else:
            criteria = await vk_evaluation_criterion_crud.get_by_vk(db, transcript.vk_id)
        
        if not criteria:
            raise ValueError(f"No evaluation criteria found for VK {transcript.vk_id}")
        
        # Analyze transcript
        suggestions = []
        
        # Create analysis prompt
        analysis_prompt = self._create_analysis_prompt(
            transcript.transcript_text, 
            criteria
        )
        
        # Get AI analysis
        loop = asyncio.get_event_loop()
        ai_response = await loop.run_in_executor(
            None,
            self._get_ai_analysis,
            analysis_prompt
        )
        
        # Parse AI response and create suggestions
        try:
            analysis_results = json.loads(ai_response)
            
            for criterion in criteria:
                criterion_result = analysis_results.get(str(criterion.id))
                if not criterion_result:
                    continue
                
                suggestion_data = {
                    "transcript_id": transcript_id,
                    "criterion_id": criterion.id,
                    "suggested_score": float(criterion_result.get("suggested_score", 0)),
                    "reasoning": criterion_result.get("reasoning", ""),
                    "key_points": criterion_result.get("key_points", []),
                    "sentiment_analysis": criterion_result.get("sentiment_analysis", {})
                }
                
                # Create suggestion in database
                suggestion = await ai_evaluation_suggestion_crud.create(db, suggestion_data)
                suggestions.append(suggestion)
                
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            raise ValueError(f"Failed to parse AI analysis response: {e}")
        
        return suggestions
    
    def _create_analysis_prompt(
        self, 
        transcript: str, 
        criteria: List[VKEvaluationCriterion]
    ) -> str:
        """Create prompt for AI analysis"""
        
        criteria_descriptions = []
        for criterion in criteria:
            criteria_descriptions.append({
                "id": str(criterion.id),
                "name": criterion.name,
                "max_points": float(criterion.max_points),
                "description": f"Evaluation criterion '{criterion.name}' with maximum {criterion.max_points} points"
            })
        
        prompt = f"""You are an expert evaluator analyzing a candidate's oral interview transcript. 
Your task is to evaluate the candidate's responses against specific evaluation criteria and provide detailed analysis.

EVALUATION CRITERIA:
{json.dumps(criteria_descriptions, indent=2)}

CANDIDATE TRANSCRIPT:
{transcript}

ANALYSIS INSTRUCTIONS:
1. For each criterion, analyze how well the candidate performed based on their responses
2. Consider communication skills, technical knowledge, problem-solving approach, and professionalism
3. Provide a suggested score (0 to max_points for each criterion)
4. Give detailed reasoning for each score
5. Extract key positive and negative points
6. Analyze communication sentiment (confidence, clarity, professionalism)

RESPONSE FORMAT:
Respond with a JSON object where each key is a criterion ID and the value contains:
{{
  "criterion_id": {{
    "suggested_score": <float between 0 and max_points>,
    "reasoning": "<detailed explanation of the score>",
    "key_points": [
      "<positive or negative observation>",
      "<another key point>"
    ],
    "sentiment_analysis": {{
      "confidence_level": "<low|medium|high>",
      "clarity_of_communication": "<poor|fair|good|excellent>", 
      "professionalism": "<low|medium|high>",
      "technical_competence": "<poor|fair|good|excellent>",
      "overall_impression": "<negative|neutral|positive>"
    }}
  }}
}}

Be objective, fair, and provide constructive feedback. Base your evaluation solely on the evidence in the transcript.
"""
        return prompt
    
    def _get_ai_analysis(self, prompt: str) -> str:
        """Get analysis from GPT-4 (synchronous method for executor)"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system", 
                    "content": "You are an expert HR evaluator. Analyze candidate interviews objectively and provide structured feedback in JSON format."
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            response_format={"type": "json_object"},
            temperature=0.3,  # Lower temperature for more consistent analysis
            max_tokens=4096
        )
        
        return response.choices[0].message.content
    
    async def get_session_summary(
        self,
        transcript_id: UUID,
        db: AsyncSession
    ) -> Dict[str, Any]:
        """
        Get comprehensive summary of candidate session with AI insights
        
        Args:
            transcript_id: ID of the transcript
            db: Database session
        
        Returns:
            Dictionary with session summary and AI insights
        """
        # Get transcript and suggestions
        transcript = await db.get(CandidateSessionTranscript, transcript_id)
        if not transcript:
            raise ValueError(f"Transcript {transcript_id} not found")
        
        suggestions = await ai_evaluation_suggestion_crud.get_by_transcript(db, transcript_id)
        
        # Calculate total suggested score
        total_suggested = sum(s.suggested_score for s in suggestions)
        max_possible = sum(float(s.criterion.max_points) for s in suggestions)
        
        # Generate overall summary
        if transcript.transcript_text:
            overall_summary = await self._generate_overall_summary(
                transcript.transcript_text,
                suggestions
            )
        else:
            overall_summary = "No transcript available for analysis."
        
        return {
            "transcript_id": transcript_id,
            "candidate_id": transcript.candidate_id,
            "vk_id": transcript.vk_id,
            "total_suggested_score": total_suggested,
            "max_possible_score": max_possible,
            "success_percentage": (total_suggested / max_possible * 100) if max_possible > 0 else 0,
            "session_duration": transcript.duration_seconds,
            "suggestions_count": len(suggestions),
            "overall_summary": overall_summary,
            "suggestions": [
                {
                    "criterion_name": s.criterion.name,
                    "suggested_score": s.suggested_score,
                    "max_points": s.criterion.max_points,
                    "reasoning": s.reasoning,
                    "key_points": s.key_points,
                    "sentiment": s.sentiment_analysis
                }
                for s in suggestions
            ]
        }
    
    async def _generate_overall_summary(
        self,
        transcript: str,
        suggestions: List[AIEvaluationSuggestion]
    ) -> str:
        """Generate overall summary of candidate performance"""
        
        prompt = f"""Based on the following candidate interview transcript and evaluation results, 
provide a concise overall summary of the candidate's performance:

TRANSCRIPT:
{transcript[:2000]}{"..." if len(transcript) > 2000 else ""}

EVALUATION RESULTS:
{json.dumps([
    {
        "criterion": s.criterion.name,
        "score": s.suggested_score,
        "max": float(s.criterion.max_points),
        "reasoning": s.reasoning[:200] + "..." if len(s.reasoning) > 200 else s.reasoning
    }
    for s in suggestions
], indent=2)}

Provide a 2-3 paragraph summary highlighting:
1. Overall strengths and areas for improvement
2. Key observations about communication style and technical competence
3. Final recommendation (strong candidate, adequate, needs improvement, etc.)

Keep the summary professional, constructive, and under 300 words.
"""
        
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            self._get_summary_from_ai,
            prompt
        )
        
        return response
    
    def _get_summary_from_ai(self, prompt: str) -> str:
        """Get summary from GPT-4 (synchronous method)"""
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert HR professional providing concise candidate evaluation summaries."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.5,
            max_tokens=500
        )
        
        return response.choices[0].message.content


# Global instance
ai_analysis_engine = AIAnalysisEngine()
