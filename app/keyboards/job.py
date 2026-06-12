from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.services.job import JOBS_CATALOG


def get_job_list(jobs: list[str], owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for job_name in jobs:
        info = JOBS_CATALOG[job_name]
        text = f"💼 {job_name} | +${info['reward']} | ⚡{info['energy_cost']}"
        builder.row(
            InlineKeyboardButton(
                text=text,
                callback_data=f"job:work:{job_name}:{owner_id}",
            )
        )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:main:{owner_id}"),
    )
    return builder.as_markup()
