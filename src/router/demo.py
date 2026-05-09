"""Demo router — 调用 StoryService 的 4 个场景。"""

from fastapi import APIRouter
from pydantic import BaseModel

from src.service.story import StoryService

route = APIRouter(tags=["demo"], prefix="/demo")


class Payload(BaseModel):
    message: str = "123"
    name: str


@route.post("/stories")
async def get_stories(payload: Payload):
    """Story0: basic AutoLoad — tasks with owner, story with owner."""
    return await StoryService.list_stories_0()


@route.get("/stories-1")
async def get_stories_1():
    """Story1: Collector + SendTo — collect task owners into related_users."""
    return await StoryService.list_stories_1()


@route.get("/stories-2")
async def get_stories_2():
    """Story2: post_* — compute total_estimate from tasks."""
    return await StoryService.list_stories_2()


@route.get("/stories-3")
async def get_stories_3():
    """Story3: ExposeAs + ancestor_context — task fullname uses story name."""
    return await StoryService.list_stories_3()
