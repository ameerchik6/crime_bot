from app.models.user import User
from app.repositories.user import UserRepository


class BankService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def deposit(self, user: User, amount: int) -> bool:
        if amount <= 0 or user.money < amount:
            return False
        user.money -= amount
        user.bank_balance += amount
        await self.user_repo.update(user)
        await self.user_repo.session.commit()
        return True

    async def withdraw(self, user: User, amount: int) -> bool:
        if amount <= 0 or user.bank_balance < amount:
            return False
        user.bank_balance -= amount
        user.money += amount
        await self.user_repo.update(user)
        await self.user_repo.session.commit()
        return True

    async def get_balance(self, user: User) -> int:
        return user.bank_balance
