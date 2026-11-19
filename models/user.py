from sqlalchemy import Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.base import Base
from models.sports import Sport

user_sports = Table(
    "user_sports",
    Base.metadata,
    Column("user_id", ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("sport_id", ForeignKey("sports.id", ondelete="CASCADE"), primary_key=True),
)

user_friends = Table(
    "user_friends",
    Base.metadata,
    Column("user_id", ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("friend_id", ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)

    sports: Mapped[list[Sport]] = relationship(
        "Sport",
        secondary=user_sports,
        lazy="selectin",
    )

    friends: Mapped[list["User"]] = relationship(
        "User",
        secondary=user_friends,
        primaryjoin=id == user_friends.c.user_id,
        secondaryjoin=id == user_friends.c.friend_id,
        lazy="selectin",
    )

    def add_sport(self, sport: Sport) -> None:
        if sport not in self.sports:
            self.sports.append(sport)

    def remove_sport(self, sport: Sport) -> None:
        if sport in self.sports:
            self.sports.remove(sport)

    def add_friend(self, friend: "User") -> None:
        if friend.id != self.id and friend not in self.friends:
            self.friends.append(friend)

    def remove_friend(self, friend: "User") -> None:
        if friend in self.friends:
            self.friends.remove(friend)