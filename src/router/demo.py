"""Demo router - demonstrates sqlmodel-nexus Core API patterns.

Endpoints mirror the original project's demo router:
- POST /demo/stories   — basic AutoLoad (tasks + owner)
- GET  /demo/stories-1 — Collector + SendTo (related_users)
- GET  /demo/stories-2 — post_* derived fields (total_estimate)
- GET  /demo/stories-3 — ExposeAs + ancestor_context (fullname)
"""

from typing import TypeVar

from fastapi import APIRouter
from pydantic import BaseModel
from sqlmodel import SQLModel, select

from src.database import async_session
from src.dtos import Story0, Story1, Story2, Story3
from src.models import Resolver

route = APIRouter(tags=["demo"], prefix="/demo")


class Payload(BaseModel):
    message: str = "123"
    name: str


StoryDTO = TypeVar("StoryDTO", bound=BaseModel)


def _get_subset_fields(dto_cls: type[StoryDTO]) -> tuple[str, ...]:
    subset_fields = getattr(dto_cls, "__subset_fields__", None)
    if not subset_fields:
        raise ValueError(f"{dto_cls.__name__} must define __subset_fields__")
    return tuple(subset_fields)


def _get_subset_entity(dto_cls: type[StoryDTO]) -> type[SQLModel]:
    entity_cls = getattr(dto_cls, "__sqlmodel_nexus_subset_source__", None)
    if entity_cls is None:
        raise ValueError(
            f"{dto_cls.__name__} must define __sqlmodel_nexus_subset_source__"
        )
    return entity_cls


async def _load_subset_dtos(dto_cls: type[StoryDTO]) -> list[StoryDTO]:
    """Load only the DTO subset fields needed for resolver input."""
    entity_cls = _get_subset_entity(dto_cls)
    subset_fields = _get_subset_fields(dto_cls)
    columns = [getattr(entity_cls, field_name) for field_name in subset_fields]

    async with async_session() as session:
        rows = (await session.exec(select(*columns))).all()

    return [dto_cls(**dict(row._mapping)) for row in rows]


@route.post("/stories")
async def get_stories(payload: Payload):
    """Story0: basic AutoLoad — tasks with owner, story with owner."""
    dtos = await _load_subset_dtos(Story0)
    return await Resolver().resolve(dtos)


@route.get("/stories-1")
async def get_stories_1():
    """Story1: Collector + SendTo — collect task owners into related_users."""
    dtos = await _load_subset_dtos(Story1)
    return await Resolver().resolve(dtos)


@route.get("/stories-2")
async def get_stories_2():
    """Story2: post_* — compute total_estimate from tasks."""
    dtos = await _load_subset_dtos(Story2)
    return await Resolver().resolve(dtos)


@route.get("/stories-3")
async def get_stories_3():
    """Story3: ExposeAs + ancestor_context — task fullname uses story name."""
    dtos = await _load_subset_dtos(Story3)
    return await Resolver().resolve(dtos)
