"""ASGI entry point for the local degree planning API."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.models.planning import PlanningRequest
from backend.routes.advisor import router as advisor_router
from backend.routes.planning import direct_evaluation_router, router
from backend.routes.schedules import router as schedules_router
from backend.routes.transcripts import router as transcripts_router

from backend.routes.student_academics import router as student_academics_router
from backend.routes.student_planner import router as student_planner_router

import os

app = FastAPI(title="Degree Planning API", version="1")

allowed_origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
frontend_origin = os.getenv("FRONTEND_ORIGIN", "").strip().rstrip("/")
if frontend_origin:
    allowed_origins.append(frontend_origin)
    
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
    expose_headers=["Retry-After"],
)
app.include_router(router)

if os.getenv("ENABLE_DIRECT_EVALUATION", "1") == "1":
    app.include_router(direct_evaluation_router)
    
app.include_router(schedules_router)
app.include_router(transcripts_router)
app.include_router(advisor_router)
app.include_router(student_academics_router)
app.include_router(student_planner_router)


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, error: RequestValidationError):
    # Report the affected request field without echoing coursework, arbitrary keys or raw input.
    locations = (e["loc"] for e in error.errors())
    fields = sorted({loc[1] for loc in locations if len(loc) > 1 and loc[1] in PlanningRequest.model_fields})
    return JSONResponse(status_code=422, content={"detail": "Invalid planning request.", "fields": fields})


@app.exception_handler(Exception)
async def internal_error(request: Request, error: Exception):
    return JSONResponse(status_code=500, content={"detail": "Unable to complete the planning request."})
