from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import String, TIMESTAMP, text
from database import Base

class Users(Base):
    __tablename__ = 'users'

    user_id: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[TIMESTAMP] = mapped_column(TIMESTAMP, nullable=False, server_default=text("now()"))


class Song(Base):
    __tablename__ = 'songs'

    id: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    song_url: Mapped[str] = mapped_column(String, nullable=False)
    thumbnail_url: Mapped[str] = mapped_column(String, nullable=False)
    artist: Mapped[str] = mapped_column(String, nullable=False)
    song_name: Mapped[str] = mapped_column(String(100), nullable=False)
    hex_code: Mapped[str] = mapped_column(String(6), nullable=False)
    user_id: Mapped[str] = mapped_column(String, nullable=False, index=True)
