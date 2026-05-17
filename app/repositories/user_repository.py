from sqlalchemy.orm import Session
from app.models.models import User, Passenger


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_username(self, username: str) -> User | None:
        return self.db.query(User).filter(User.username == username).first()

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.query(User).filter(User.id == user_id).first()

    def get_all(self) -> list[User]:
        return self.db.query(User).all()

    def add(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update(self, user: User) -> User:
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete(self, user_id: int) -> None:
        user = self.get_by_id(user_id)
        if user:
            self.db.delete(user)
            self.db.commit()

    def exists(self, username: str) -> bool:
        return self.db.query(User).filter(User.username == username).count() > 0

    def get_by_role(self, role: str) -> list[User]:
        return self.db.query(User).filter(User.role == role).all()

    def get_passenger_by_username(self, username: str) -> Passenger | None:
        user = self.db.query(User).filter(
            User.username == username, User.role == "Passenger"
        ).first()
        if not user:
            return None
        return self.db.query(Passenger).filter(Passenger.id == user.id).first()
