from sqlalchemy.ext.asyncio import AsyncSession


class BaseRepository:
    def __init__(self, session: AsyncSession, group_id: int):
        self.session = session
        self.group_id = group_id
