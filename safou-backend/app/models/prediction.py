import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, Numeric, SmallInteger, Text, Uuid, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.model_version import ModelVersion
from app.models.plum_class import PlumClass
from app.models.user import User


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    model_version_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("model_versions.id", ondelete="RESTRICT"), nullable=False
    )
    image_path: Mapped[str] = mapped_column(Text, nullable=False)
    predicted_class_id: Mapped[int] = mapped_column(
        SmallInteger, ForeignKey("classes.id", ondelete="RESTRICT"), nullable=False
    )
    confidence: Mapped[float] = mapped_column(Numeric(5, 4, asdecimal=False), nullable=False)
    # {nom_de_classe: probabilité}
    probs: Mapped[dict] = mapped_column(JSON().with_variant(JSONB, "postgresql"), nullable=False)
    validated_class_id: Mapped[int | None] = mapped_column(
        SmallInteger, ForeignKey("classes.id", ondelete="RESTRICT")
    )
    validated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped[User] = relationship(lazy="joined")
    model_version: Mapped[ModelVersion] = relationship(lazy="joined")
    predicted_class: Mapped[PlumClass] = relationship(foreign_keys=[predicted_class_id], lazy="joined")
    validated_class: Mapped[PlumClass | None] = relationship(
        foreign_keys=[validated_class_id], lazy="joined"
    )

    @property
    def is_validated(self) -> bool:
        return self.validated_class_id is not None

    @property
    def is_correct(self) -> bool | None:
        if self.validated_class_id is None:
            return None
        return self.validated_class_id == self.predicted_class_id
