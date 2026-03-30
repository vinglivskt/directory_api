from sqlalchemy import ForeignKey, String, orm
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Activity(Base):
    __tablename__ = "activities"

    def validate(self):
        # Внутри SQLAlchemy в момент установки атрибутов при __init__ возможны
        # временные значения `None`. Валидируем только когда `level` уже задан.
        if self.level is None:
            return

        if self.level < 1 or self.level > 3:
            raise ValueError("Activity level must be between 1 and 3")
        # Ограничения по родительской активности и глубине проверяются на уровне
        # сервиса в `ActivityService` для POST/PUT эндпоинтов.

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    level: Mapped[int] = mapped_column(nullable=False)
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("activities.id", ondelete="SET NULL"), nullable=True
    )

    @orm.validates("level", "parent_id")
    def validate_fields(self, key, value):
        self.validate()
        return value

    parent = relationship("Activity", remote_side=[id], back_populates="children")
    children = relationship("Activity", back_populates="parent")
    organization_links = relationship(
        "OrganizationActivity",
        back_populates="activity",
        cascade="all, delete-orphan",
        overlaps="organizations",
    )
    organizations = relationship(
        "Organization",
        secondary="organization_activities",
        back_populates="activities",
        overlaps="organization_links",
    )
