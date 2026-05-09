"""FastAPI application entry point — GraphQL + MCP + demo router."""

from contextlib import asynccontextmanager
from typing import Any, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, PlainTextResponse
from pydantic import BaseModel

from src.database import async_session, init_db
from src.models import BaseEntity
from sqlmodel_nexus import (
    GraphQLHandler,
    UseCaseAppConfig,
    create_use_case_mcp_server,
    create_use_case_voyager,
)
from sqlmodel_nexus.mcp import create_mcp_server


# ── GraphQL handler ───────────────────────────────────────────────────

graphql_handler = GraphQLHandler(
    base=BaseEntity,
    session_factory=async_session,
)


# ── MCP server ────────────────────────────────────────────────────────

mcp = create_mcp_server(
    apps=[{
        "name": "task_management",
        "base": BaseEntity,
        "session_factory": async_session,
        "description": "Task management system with users, teams, sprints, stories and tasks.",
    }],
    name="Task Management MCP Server",
    allow_mutation=True,
)
mcp_app = mcp.http_app(path="/")


# ── FastAPI app ───────────────────────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="sqlmodel-nexus Demo",
    description="Task management demo using sqlmodel-nexus",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Demo router ───────────────────────────────────────────────────────

import src.router.demo as demo_router  # noqa: E402

app.include_router(demo_router.route)


# ── GraphQL endpoints ─────────────────────────────────────────────────


class GraphQLRequest(BaseModel):
    query: str
    variables: Optional[dict[str, Any]] = None
    operation_name: Optional[str] = None


@app.get("/graphql", response_class=HTMLResponse)
async def graphiql_playground():
    """GraphiQL interactive playground."""
    return graphql_handler.get_graphiql_html()


@app.post("/graphql")
async def graphql_endpoint(req: GraphQLRequest):
    """GraphQL query endpoint."""
    return await graphql_handler.execute(
        query=req.query,
        variables=req.variables,
        operation_name=req.operation_name,
    )


@app.get("/schema", response_class=PlainTextResponse)
async def graphql_schema():
    """GraphQL Schema SDL endpoint."""
    return graphql_handler.get_sdl()


# ── MCP endpoint (entity-level CRUD) ─────────────────────────────────

app.mount("/mcp", mcp_app)


# ── UseCase MCP endpoint (DTO-level business methods) ────────────────

from src.service.story import StoryService  # noqa: E402

use_case_mcp = create_use_case_mcp_server(
    apps=[
        UseCaseAppConfig(
            name="story_demo",
            services=[StoryService],
            description="Story demo with Core API patterns",
        ),
    ],
    name="Story UseCase MCP",
)
use_case_mcp_app = use_case_mcp.http_app(path="/")

app.mount("/mcp-usecase", use_case_mcp_app)


# ── Voyager visualization ────────────────────────────────────────────

from src.models import er  # noqa: E402

voyager_app = create_use_case_voyager(
    services=[StoryService],
    er_manager=er,
    name="Task Management Demo",
)

app.mount("/voyager", voyager_app)
