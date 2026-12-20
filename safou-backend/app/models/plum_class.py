from sqlalchemy import SmallInteger, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class PlumClass(Base):
    """Table de référence des 6 classes. `id` = indice de sortie du modèle."""

    __tablename__ = "classes"

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=False)
    name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    label_fr: Mapped[str] = mapped_column(Text, nullable=False)
