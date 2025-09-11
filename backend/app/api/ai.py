from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from ..services.ai_service import generate_project_description_and_roadmap, analyze_project_progress

router = APIRouter()

class IdeaRequest(BaseModel):
    idea: str

class AnalyzeRequest(BaseModel):
    project_description: str
    completed_tasks: List[str]
    total_tasks: List[str]

@router.post("/generate-project")
async def generate_project(data: IdeaRequest) -> Dict[str, Any]:
    result = await generate_project_description_and_roadmap(data.idea)
    if not result:
        raise HTTPException(status_code=500, detail="AI generation failed")
    return result

@router.post("/analyze-progress")
async def analyze_progress(data: AnalyzeRequest) -> Dict[str, Any]:
    result = await analyze_project_progress(
        project_description=data.project_description,
        completed_tasks=data.completed_tasks,
        total_tasks=data.total_tasks,
    )
    if not result:
        raise HTTPException(status_code=500, detail="AI analysis failed")
    return result
