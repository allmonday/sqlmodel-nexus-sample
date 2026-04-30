"""DefineSubset DTOs for the demo endpoints.

Corresponds to the 4 demo schemas in the original project:
- Story0: basic AutoLoad (tasks + owner)
- Story1: Collector + SendTo (related_users)
- Story2: post_* derived fields (total_estimate)
- Story3: ExposeAs + ancestor_context (fullname)
"""

from __future__ import annotations

from typing import Annotated

from sqlmodel_nexus import Collector, DefineSubset, SendTo, SubsetConfig

from src.models import Story, Task, User


# ── Base DTO ──────────────────────────────────────────────────────────


class UserDTO(DefineSubset):
    __subset__ = (User, ("id", "name", "level"))


# ── Demo Story0: basic AutoLoad ──────────────────────────────────────
# Story with tasks (each with owner) and story owner


class Task0(DefineSubset):
    __subset__ = (Task, ("id", "name", "owner_id", "story_id", "estimate"))

    owner: UserDTO | None = None


class Story0(DefineSubset):
    __subset__ = (Story, ("id", "name", "owner_id", "sprint_id"))

    tasks: list[Task0] = []
    owner: UserDTO | None = None


# ── Demo Story1: Collector + SendTo ──────────────────────────────────
# Collect all task owners into related_users


class Task1(DefineSubset):
    __subset__ = (Task, ("id", "name", "owner_id", "story_id", "estimate"))

    owner: Annotated[UserDTO | None, SendTo("related_users")] = None


class Story1(DefineSubset):
    __subset__ = (Story, ("id", "name", "owner_id"))

    tasks: list[Task1] = []
    owner: UserDTO | None = None
    related_users: list[UserDTO] = []

    def post_related_users(self, collector=Collector("related_users")):
        return collector.values()


# ── Demo Story2: post_* derived fields ────────────────────────────────
# Compute total_estimate from tasks


class Task2(DefineSubset):
    __subset__ = (Task, ("id", "name", "owner_id", "story_id", "estimate"))

    owner: UserDTO | None = None


class Story2(DefineSubset):
    __subset__ = (Story, ("id", "name", "owner_id"))

    tasks: list[Task2] = []
    owner: UserDTO | None = None
    total_estimate: int = 0

    def post_total_estimate(self):
        return sum(t.estimate for t in self.tasks)


# ── Demo Story3: ExposeAs + ancestor_context ──────────────────────────
# Story exposes name as 'story_name', Task uses ancestor_context


class Task3(DefineSubset):
    __subset__ = (Task, ("id", "name", "owner_id", "story_id", "estimate"))

    owner: UserDTO | None = None
    fullname: str = ""

    def post_fullname(self, ancestor_context=None):
        ctx = ancestor_context or {}
        return f'{ctx.get("story_name", "")} - {self.name}'


class Story3(DefineSubset):
    __subset__ = SubsetConfig(
        kls=Story,
        fields=["id", "name", "owner_id"],
        expose_as=[("name", "story_name")],
    )

    tasks: list[Task3] = []
    owner: UserDTO | None = None
