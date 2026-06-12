import random
from datetime import datetime, timedelta, timezone

from app.models.user import User
from app.repositories.user import UserRepository


class DailyService:
    DAILY_MIN = 100
    DAILY_MAX = 500
    COOLDOWN = timedelta(hours=24)

    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def claim_daily(self, user: User) -> int | None:
        now = datetime.now(timezone.utc)
        if user.last_daily and (now - user.last_daily) < self.COOLDOWN:
            return None

        amount = random.randint(self.DAILY_MIN, self.DAILY_MAX)
        user.money += amount
        user.last_daily = now
        await self.user_repo.update(user)
        await self.user_repo.session.commit()
        return amount

    async def get_time_left(self, user: User) -> timedelta | None:
        if not user.last_daily:
            return None
        now = datetime.now(timezone.utc)
        delta = self.COOLDOWN - (now - user.last_daily)
        if delta.total_seconds() <= 0:
            return None
        return delta
