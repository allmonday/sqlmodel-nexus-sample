"""Story UseCaseService — 4 个场景演示 Core API 模式。"""

from sqlmodel_nexus import UseCaseService, build_dto_select, query

from src.database import async_session
from src.dtos import Story0, Story1, Story2, Story3
from src.models import Resolver


class StoryService(UseCaseService):
    """Story 查询服务 — 4 个场景演示 Core API 模式。"""

    @query
    async def list_stories_0(cls) -> list[Story0]:
        """Story0: basic AutoLoad — tasks with owner, story with owner."""
        stmt = build_dto_select(Story0)
        async with async_session() as session:
            rows = (await session.exec(stmt)).all()
        dtos = [Story0(**dict(row._mapping)) for row in rows]
        return await Resolver().resolve(dtos)

    @query
    async def list_stories_1(cls) -> list[Story1]:
        """Story1: Collector + SendTo — collect task owners into related_users."""
        stmt = build_dto_select(Story1)
        async with async_session() as session:
            rows = (await session.exec(stmt)).all()
        dtos = [Story1(**dict(row._mapping)) for row in rows]
        return await Resolver().resolve(dtos)

    @query
    async def list_stories_2(cls) -> list[Story2]:
        """Story2: post_* — compute total_estimate from tasks."""
        stmt = build_dto_select(Story2)
        async with async_session() as session:
            rows = (await session.exec(stmt)).all()
        dtos = [Story2(**dict(row._mapping)) for row in rows]
        return await Resolver().resolve(dtos)

    @query
    async def list_stories_3(cls) -> list[Story3]:
        """Story3: ExposeAs + ancestor_context — task fullname uses story name."""
        stmt = build_dto_select(Story3)
        async with async_session() as session:
            rows = (await session.exec(stmt)).all()
        dtos = [Story3(**dict(row._mapping)) for row in rows]
        return await Resolver().resolve(dtos)
