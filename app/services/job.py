from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.stats import Stats
from app.repositories.user import UserRepository

JOBS_CATALOG: dict[str, dict] = {
    "Доставщик пиццы": {"reward": 100, "energy_cost": 15, "time_minutes": 0},
    "Грузчик": {"reward": 200, "energy_cost": 25, "time_minutes": 0},
    "Хакер": {"reward": 500, "energy_cost": 40, "time_minutes": 0, "min_intellect": 5},
    "Курьер": {"reward": 150, "energy_cost": 20, "time_minutes": 0},
    "Охранник": {"reward": 300, "energy_cost": 30, "time_minutes": 0, "min_strength": 5},
}


class JobService:
    def __init__(self, session: AsyncSession, group_id: int):
        self.session = session
        self.group_id = group_id
        self.user_repo = UserRepository(session, group_id)

    def get_available_jobs(self, user: User, stats: Stats | None) -> list[str]:
        available = []
        for name, info in JOBS_CATALOG.items():
            min_intellect = info.get("min_intellect", 0)
            min_strength = info.get("min_strength", 0)
            if min_intellect and (not stats or stats.intellect < min_intellect):
                continue
            if min_strength and (not stats or stats.strength < min_strength):
                continue
            available.append(name)
        return available

    async def work(self, user: User, job_name: str, stats: Stats | None) -> str:
        if job_name not in JOBS_CATALOG:
            return "❌ Неизвестная работа!"

        job = JOBS_CATALOG[job_name]

        if user.energy < job["energy_cost"]:
            return "❌ Недостаточно энергии!"

        min_intellect = job.get("min_intellect", 0)
        min_strength = job.get("min_strength", 0)
        if min_intellect and (not stats or stats.intellect < min_intellect):
            return f"❌ Нужен интеллект {min_intellect}!"
        if min_strength and (not stats or stats.strength < min_strength):
            return f"❌ Нужна сила {min_strength}!"

        user.energy -= job["energy_cost"]
        user.money += job["reward"]
        await self.user_repo.update(user)
        await self.session.commit()

        return (
            f"💼 Ты поработал как «{job_name}»!\n\n"
            f"💰 Заработок: +${job['reward']}\n"
            f"⚡ Энергия: -{job['energy_cost']}\n\n"
            f"💰 Всего: ${user.money}\n"
            f"⚡ Энергия: {user.energy}/100"
        )
