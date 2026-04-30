"""Database configuration and seed data."""

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel import SQLModel, select
from sqlmodel.ext.asyncio.session import AsyncSession

engine = create_async_engine("sqlite+aiosqlite://", echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db() -> None:
    """Create tables and seed initial data."""
    from src.models import Sprint, Story, Task, Team, TeamUser, User

    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    async with async_session() as session:
        existing = await session.exec(select(User))
        if existing.first():
            return

        # --- Users ---
        users = [
            User(id=1, name="John", level="senior"),
            User(id=2, name="Eric", level="junior"),
            User(id=3, name="Tim", level="junior"),
            User(id=4, name="Mark", level="senior"),
            User(id=5, name="Ross", level="senior"),
            User(id=6, name="Golden", level="senior"),
            User(id=7, name="Cindy", level="junior"),
        ]
        for u in users:
            session.add(u)
        await session.commit()

        # --- Teams ---
        teams = [
            Team(id=1, name="team-A"),
            Team(id=2, name="team-B"),
        ]
        for t in teams:
            session.add(t)
        await session.commit()

        # --- Team-User associations ---
        team_users = [
            TeamUser(id=1, user_id=1, team_id=1),
            TeamUser(id=2, user_id=2, team_id=1),
            TeamUser(id=3, user_id=3, team_id=1),
            TeamUser(id=4, user_id=4, team_id=1),
            TeamUser(id=5, user_id=5, team_id=2),
            TeamUser(id=6, user_id=6, team_id=2),
            TeamUser(id=7, user_id=7, team_id=2),
        ]
        for tu in team_users:
            session.add(tu)
        await session.commit()

        # --- Sprints ---
        sprints = [
            Sprint(id=1, name="Sprint A W1", status="close", team_id=1),
            Sprint(id=2, name="Sprint A W3", status="active", team_id=1),
            Sprint(id=3, name="Sprint A W5", status="plan", team_id=1),
            Sprint(id=4, name="Sprint B W1", status="close", team_id=2),
            Sprint(id=5, name="Sprint B W3", status="active", team_id=2),
            Sprint(id=6, name="Sprint B W5", status="plan", team_id=2),
        ]
        for s in sprints:
            session.add(s)
        await session.commit()

        # --- Stories ---
        stories = [
            Story(id=1, name="deliver a MVP", owner_id=1, sprint_id=1),
            Story(id=2, name="some tests", owner_id=1, sprint_id=1),
            Story(id=3, name="deliver a better MVP", owner_id=2, sprint_id=2),
            Story(id=4, name="more tests", owner_id=2, sprint_id=2),
            Story(id=5, name="next phase design", owner_id=2, sprint_id=3),
            Story(id=6, name="non function requirements", owner_id=2, sprint_id=3),
            Story(id=7, name="requirement collection", owner_id=5, sprint_id=4),
            Story(id=8, name="UI/UX design", owner_id=5, sprint_id=5),
            Story(id=9, name="prod design", owner_id=6, sprint_id=6),
        ]
        for s in stories:
            session.add(s)
        await session.commit()

        # --- Tasks ---
        tasks = [
            Task(id=1, name="mvp tech design", owner_id=2, story_id=1, estimate=3),
            Task(id=2, name="implementation", owner_id=2, story_id=1, estimate=5),
            Task(id=3, name="tests", owner_id=2, story_id=1, estimate=2),
            Task(id=4, name="code review", owner_id=2, story_id=1, estimate=4),
            Task(id=5, name="xxx-1", owner_id=3, story_id=2, estimate=3),
            Task(id=6, name="xxx-2", owner_id=4, story_id=3, estimate=5),
            Task(id=7, name="xxx-3", owner_id=2, story_id=4, estimate=2),
            Task(id=8, name="xxx-4", owner_id=5, story_id=5, estimate=4),
            Task(id=9, name="xxx-5", owner_id=2, story_id=6, estimate=3),
            Task(id=10, name="xxx-6", owner_id=5, story_id=7, estimate=5),
            Task(id=11, name="xxx-7", owner_id=5, story_id=8, estimate=2),
            Task(id=12, name="xxx-6", owner_id=7, story_id=9, estimate=4),
            Task(id=13, name="xxx-7", owner_id=6, story_id=9, estimate=3),
        ]
        for t in tasks:
            session.add(t)
        await session.commit()
