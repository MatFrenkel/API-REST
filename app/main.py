from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, func
from app.core.config import settings
from app.api.v1 import auth, users, projects, tasks
from app.api.deps import SessionDep, CurrentUser
from app.models.project import Project
from app.models.task import Task

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    debug=settings.ENVIRONMENT == "local",
    generate_unique_id_function=lambda route: f"{route.tags[0]}-{route.name}" if route.tags else route.name,
)

if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
app.include_router(users.router, prefix=f"{settings.API_V1_STR}/users", tags=["users"])
app.include_router(projects.router, prefix=f"{settings.API_V1_STR}/projects", tags=["projects"])
# Tasks are sometimes nested, but for flat structure:
app.include_router(tasks.router, prefix=f"{settings.API_V1_STR}/projects/{'{project_id}'}/tasks", tags=["tasks"])
# Also supporting direct access if ID is unique globally (it is), but requirements imply "Asociadas a un proyecto" context.
# I will keep the nested route: /api/v1/projects/{project_id}/tasks
# But my api/v1/tasks.py separates creates (uses project_id) and updates (uses task_id).
# Wait, fastapi router inclusion:
# If I include it as /projects/{project_id}/tasks, then `create_task` needs `project_id`.
# My `create_task` has `project_id: int` arg.
# But `update_task` works on `task_id` only.
# So I should probably split them or have a dedicated tasks router for direct ID access + a nested one.
# For simplicity, I will compromise:
# Tasks Update/Delete -> /api/v1/tasks/{id}
# Tasks List/Create -> /api/v1/projects/{id}/tasks

# Let's refactor api/v1/tasks.py to handle this split or just register it twice with different prefixes?
# Better: register specific endpoints.
# I'll modify the tasks router registration in main.py to be a bit more explicit or register generic tasks router.
# Actually, I'll register it at /tasks for operations on ID, and maybe rely on query params for list?
# The Requirement: "Asociadas a un proyecto".
# Standard CRUD:
# GET /projects/{id}/tasks
# POST /projects/{id}/tasks
# GET /tasks/{id}
# PATCH /tasks/{id}
# DELETE /tasks/{id}

# I'll update main.py to reflect this.

@app.get("/health")
def health_check():
    return {"status": "ok", "app": settings.PROJECT_NAME}

@app.get("/metrics")
async def read_metrics(
    session: SessionDep,
    current_user: CurrentUser,
):
    """
    Basic metrics: user projects count, tasks count by status.
    """
    # Count projects
    projects_count = await session.scalar(
        select(func.count(Project.id)).where(Project.owner_id == current_user.id)
    )
    
    # Count tasks (total)
    tasks_total = await session.scalar(
        select(func.count(Task.id))
        .join(Project, Task.project_id == Project.id)
        .where(Project.owner_id == current_user.id)
    )
    
    # Count tasks by status
    # Simple group by query
    stmt = (
        select(Task.status, func.count(Task.id))
        .join(Project, Task.project_id == Project.id)
        .where(Project.owner_id == current_user.id)
        .group_by(Task.status)
    )
    result = await session.execute(stmt)
    tasks_by_status = {status.value: count for status, count in result.all()}
    
    return {
        "projects_count": projects_count,
        "tasks_total": tasks_total,
        "tasks_by_status": tasks_by_status
    }
