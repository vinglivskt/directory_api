from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    building_id: Mapped[int] = mapped_column(
        ForeignKey("buildings.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    building = relationship("Building", back_populates="organizations")
    phones = relationship(
        "OrganizationPhone", back_populates="organization", cascade="all, delete-orphan"
    )

    activity_links = relationship(
        "OrganizationActivity",
        back_populates="organization",
        cascade="all, delete-orphan",
        overlaps="activities,organizations",
    )

    activities = relationship(
        "Activity",
        secondary="organization_activities",
        back_populates="organizations",
        overlaps="activity_links,organization_links",
    )


class OrganizationPhone(Base):
    __tablename__ = "organization_phones"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    phone: Mapped[str] = mapped_column(String(50), nullable=False)

    organization = relationship("Organization", back_populates="phones")


class OrganizationActivity(Base):
    __tablename__ = "organization_activities"
    __table_args__ = (
        UniqueConstraint(
            "organization_id", "activity_id", name="uq_organization_activity"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    activity_id: Mapped[int] = mapped_column(
        ForeignKey("activities.id", ondelete="CASCADE"), nullable=False, index=True
    )

    organization = relationship(
        "Organization",
        back_populates="activity_links",
        overlaps="activities,organizations",
    )
    activity = relationship(
        "Activity",
        back_populates="organization_links",
        overlaps="activities,organizations",
    )
