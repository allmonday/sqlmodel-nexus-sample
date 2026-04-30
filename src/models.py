"""SQLModel entity definitions with @query/@mutation and ErManager setup."""

from typing import Optional

from sqlmodel import Field, Relationship, SQLModel, select

from sqlmodel_nexus import ErManager, mutation, query

from src.database import async_session


# ── BaseEntity — used by GraphQLHandler and MCP for entity discovery ──


class BaseEntity(SQLModel):
    """Base class for all task-management entities."""
    pass


# ── Entities ──────────────────────────────────────────────────────────


class User(BaseEntity, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    level: str

    # ORM relationships
    owned_tasks: list["Task"] = Relationship(back_populates="owner")  # noqa: F821
    owned_stories: list["Story"] = Relationship(back_populates="owner")  # noqa: F821

    @query
    async def get_users(cls) -> list["User"]:
        async with async_session() as session:
            result = await session.exec(select(cls))
            return list(result.all())

    @mutation
    async def create_user(cls, name: str, level: str = "user") -> "User":
        async with async_session() as session:
            user = cls(name=name, level=level)
            session.add(user)
            await session.commit()
            await session.refresh(user)
            return user

    @mutation
    async def update_user(
        cls, id: int, name: str | None = None, level: str | None = None
    ) -> Optional["User"]:
        async with async_session() as session:
            user = await session.get(cls, id)
            if user is None:
                return None
            if name is not None:
                user.name = name
            if level is not None:
                user.level = level
            await session.commit()
            await session.refresh(user)
            return user

    @mutation
    async def delete_user(cls, id: int) -> bool:
        async with async_session() as session:
            user = await session.get(cls, id)
            if user is None:
                return False
            await session.delete(user)
            await session.commit()
            return True


class TeamUser(BaseEntity, table=True):
    __tablename__ = "team_user"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    team_id: int = Field(foreign_key="team.id")


class Team(BaseEntity, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str

    # ORM relationships
    sprints: list["Sprint"] = Relationship(  # noqa: F821
        back_populates="team",
        sa_relationship_kwargs={"order_by": "Sprint.id"},
    )
    users: list["User"] = Relationship(
        link_model=TeamUser,
        sa_relationship_kwargs={"order_by": "User.id"},
    )

    @query
    async def get_teams(cls) -> list["Team"]:
        async with async_session() as session:
            result = await session.exec(select(cls))
            return list(result.all())

    @mutation
    async def create_team(cls, name: str) -> "Team":
        async with async_session() as session:
            team = cls(name=name)
            session.add(team)
            await session.commit()
            await session.refresh(team)
            return team

    @mutation
    async def update_team(cls, id: int, name: str | None = None) -> Optional["Team"]:
        async with async_session() as session:
            team = await session.get(cls, id)
            if team is None:
                return None
            if name is not None:
                team.name = name
            await session.commit()
            await session.refresh(team)
            return team

    @mutation
    async def delete_team(cls, id: int) -> bool:
        async with async_session() as session:
            team = await session.get(cls, id)
            if team is None:
                return False
            await session.delete(team)
            await session.commit()
            return True

    # ── 聚合根: Team 管理 Sprint ──
    @mutation
    async def create_sprint(cls, team_id: int, name: str, status: str = "planning") -> "Sprint":  # noqa: F821
        async with async_session() as session:
            sprint = Sprint(team_id=team_id, name=name, status=status)  # noqa: F821
            session.add(sprint)
            await session.commit()
            await session.refresh(sprint)
            return sprint

    @mutation
    async def delete_sprint(cls, id: int) -> bool:
        async with async_session() as session:
            sprint = await session.get(Sprint, id)  # noqa: F821
            if sprint is None:
                return False
            await session.delete(sprint)
            await session.commit()
            return True

    # ── 聚合根: Team 管理成员 ──
    @mutation
    async def add_team_member(cls, team_id: int, user_id: int) -> bool:
        async with async_session() as session:
            tu = TeamUser(team_id=team_id, user_id=user_id)
            session.add(tu)
            await session.commit()
            return True

    @mutation
    async def remove_team_member(cls, team_id: int, user_id: int) -> bool:
        async with async_session() as session:
            tu = await session.exec(
                select(TeamUser).where(
                    TeamUser.team_id == team_id, TeamUser.user_id == user_id
                )
            )
            tu_obj = tu.first()
            if tu_obj is None:
                return False
            await session.delete(tu_obj)
            await session.commit()
            return True


class Sprint(BaseEntity, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    status: str
    team_id: int = Field(foreign_key="team.id")

    # ORM relationships
    team: Optional["Team"] = Relationship(back_populates="sprints")  # noqa: F821
    stories: list["Story"] = Relationship(  # noqa: F821
        back_populates="sprint",
        sa_relationship_kwargs={"order_by": "Story.id"},
    )

    @query
    async def get_sprints(cls) -> list["Sprint"]:
        async with async_session() as session:
            result = await session.exec(select(cls))
            return list(result.all())

    @mutation
    async def update_sprint(
        cls, id: int, name: str | None = None, status: str | None = None
    ) -> Optional["Sprint"]:
        async with async_session() as session:
            sprint = await session.get(cls, id)
            if sprint is None:
                return None
            if name is not None:
                sprint.name = name
            if status is not None:
                sprint.status = status
            await session.commit()
            await session.refresh(sprint)
            return sprint

    # ── 聚合根: Sprint 管理 Story ──
    @mutation
    async def create_story(cls, sprint_id: int, name: str, owner_id: int) -> "Story":  # noqa: F821
        async with async_session() as session:
            story = Story(sprint_id=sprint_id, name=name, owner_id=owner_id)  # noqa: F821
            session.add(story)
            await session.commit()
            await session.refresh(story)
            return story

    @mutation
    async def delete_story(cls, id: int) -> bool:
        async with async_session() as session:
            story = await session.get(Story, id)  # noqa: F821
            if story is None:
                return False
            await session.delete(story)
            await session.commit()
            return True


class Story(BaseEntity, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    owner_id: int = Field(foreign_key="user.id")
    sprint_id: int = Field(foreign_key="sprint.id")

    # ORM relationships
    owner: Optional["User"] = Relationship(back_populates="owned_stories")  # noqa: F821
    sprint: Optional["Sprint"] = Relationship(back_populates="stories")  # noqa: F821
    tasks: list["Task"] = Relationship(  # noqa: F821
        back_populates="story",
        sa_relationship_kwargs={"order_by": "Task.id"},
    )

    @query
    async def get_stories(cls) -> list["Story"]:
        async with async_session() as session:
            result = await session.exec(select(cls))
            return list(result.all())

    @mutation
    async def update_story(
        cls, id: int, name: str | None = None, owner_id: int | None = None
    ) -> Optional["Story"]:
        async with async_session() as session:
            story = await session.get(cls, id)
            if story is None:
                return None
            if name is not None:
                story.name = name
            if owner_id is not None:
                story.owner_id = owner_id
            await session.commit()
            await session.refresh(story)
            return story

    # ── 聚合根: Story 管理 Task ──
    @mutation
    async def create_task(
        cls, story_id: int, name: str, owner_id: int, estimate: int = 0
    ) -> "Task":  # noqa: F821
        async with async_session() as session:
            task = Task(story_id=story_id, name=name, owner_id=owner_id, estimate=estimate)  # noqa: F821
            session.add(task)
            await session.commit()
            await session.refresh(task)
            return task

    @mutation
    async def delete_task(cls, id: int) -> bool:
        async with async_session() as session:
            task = await session.get(Task, id)  # noqa: F821
            if task is None:
                return False
            await session.delete(task)
            await session.commit()
            return True


class Task(BaseEntity, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    owner_id: int = Field(foreign_key="user.id")
    story_id: int = Field(foreign_key="story.id")
    estimate: int

    # ORM relationships
    owner: Optional["User"] = Relationship(back_populates="owned_tasks")  # noqa: F821
    story: Optional["Story"] = Relationship(back_populates="tasks")  # noqa: F821

    @query
    async def get_tasks(cls) -> list["Task"]:
        async with async_session() as session:
            result = await session.exec(select(cls))
            return list(result.all())

    @mutation
    async def update_task(
        cls,
        id: int,
        name: str | None = None,
        owner_id: int | None = None,
        estimate: int | None = None,
    ) -> Optional["Task"]:
        async with async_session() as session:
            task = await session.get(cls, id)
            if task is None:
                return None
            if name is not None:
                task.name = name
            if owner_id is not None:
                task.owner_id = owner_id
            if estimate is not None:
                task.estimate = estimate
            await session.commit()
            await session.refresh(task)
            return task


# ── ErManager + Resolver ──────────────────────────────────────────────

er = ErManager(
    entities=[User, TeamUser, Team, Sprint, Story, Task],
    session_factory=async_session,
)
Resolver = er.create_resolver()
