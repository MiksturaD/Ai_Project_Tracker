from fastapi import APIRouter, Path

router = APIRouter()

@router.get("/{project_id}/tasks", summary="List tasks for a project")
async def list_project_tasks(project_id: int = Path(..., ge=1)):
	return []

@router.post("/{project_id}/tasks", summary="Create a task in a project")
async def create_task(project_id: int = Path(..., ge=1)):
	return {"id": 1, "project_id": project_id}
