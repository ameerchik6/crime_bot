from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class PatrolService:
    """Сервис для патруля и повышения уровня розыска"""

    async def do_patrol(self, user: User, session: AsyncSession) -> dict:
        """Выполнить патруль и повысить уровень розыска"""
        if user.wanted_level >= 5:
            return {"success": False, "reason": "max_wanted"}

        user.wanted_level += 1
        await session.flush()

        return {
            "success": True,
            "new_wanted_level": user.wanted_level,
            "is_wanted": user.wanted_level > 0
        }

    def get_wanted_status(self, wanted_level: int) -> str:
        """Получить статус розыска"""
        if wanted_level == 0:
            return "Чистое досье"
        elif wanted_level == 1:
            return "Под наблюдением"
        elif wanted_level == 2:
            return "Разыскивается"
        elif wanted_level == 3:
            return "Особо разыскивается"
        elif wanted_level == 4:
            return "В розыске"
        else:
            return "Государственный преступник"
