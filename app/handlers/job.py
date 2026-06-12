from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.db.session import async_session
from app.repositories.user import UserRepository
from app.services.job import JobService
from app.keyboards.job import get_job_list
from app.utils.owner_check import check_owner
from app.utils.safe_edit import safe_edit

router = Router()


@router.callback_query(F.data.startswith("menu:job:"))
async def menu_job(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    owner_id = int(parts[2])
    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        stats = await user_repo.get_stats(user.id)
        job_service = JobService(session, group_id)
        available = job_service.get_available_jobs(user, stats)

        if not available:
            await callback.answer("Нет доступных работ!", show_alert=True)
            return

        text = (
            f"💼 Работа\n\n"
            f"💰 Деньги: ${user.money}\n"
            f"⚡ Энергия: {user.energy}/100\n\n"
            f"Выбери работу:"
        )
        await safe_edit(callback, text, reply_markup=get_job_list(available, owner_id))
        await callback.answer()


@router.callback_query(F.data.startswith("job:work:"))
async def job_work(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    job_name = parts[2]
    owner_id = int(parts[3])
    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        stats = await user_repo.get_stats(user.id)
        job_service = JobService(session, group_id)
        result = await job_service.work(user, job_name, stats)

        available = job_service.get_available_jobs(user, stats)
        await safe_edit(callback, result, reply_markup=get_job_list(available, owner_id))
        await callback.answer()
