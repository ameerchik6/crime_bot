import random

from app.models.user import User
from sqlalchemy.ext.asyncio import AsyncSession


class RouletteService:
    COLORS = {
        "red": 48.6,
        "black": 48.6,
        "green": 2.8,
    }
    MULTIPLIERS = {"red": 2, "black": 2, "green": 14}

    async def bet(self, user: User, session: AsyncSession, amount: int, color: str) -> dict:
        if color not in self.COLORS:
            return {"success": False, "reason": "invalid_color"}
        if user.money < amount:
            return {"success": False, "reason": "no_money"}

        user.money -= amount

        result = random.choices(
            list(self.COLORS.keys()),
            weights=list(self.COLORS.values()),
        )[0]

        if result == color:
            win = amount * self.MULTIPLIERS[color]
            user.money += win
            return {"success": True, "won": True, "result": result, "win": win}

        return {"success": True, "won": False, "result": result}


class SlotsService:
    SYMBOLS = ['🍒', '🍋', '🍊', '🍇', '💎', '7️⃣']

    async def spin(self, user: User, session: AsyncSession, bet_amount: int) -> dict:
        if user.money < bet_amount:
            return {"success": False, "reason": "no_money"}

        user.money -= bet_amount

        reels = [random.choice(self.SYMBOLS) for _ in range(3)]

        if reels[0] == reels[1] == reels[2]:
            win = bet_amount * 10
            user.money += win
            return {"success": True, "reels": reels, "won": True, "win": win}

        if reels[0] == reels[1] or reels[1] == reels[2] or reels[0] == reels[2]:
            win = bet_amount * 2
            user.money += win
            return {"success": True, "reels": reels, "won": True, "win": win}

        return {"success": True, "reels": reels, "won": False}
