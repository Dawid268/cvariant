import uuid

from sqlalchemy import Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.core.models import TimestampMixin, UUIDPrimaryKeyMixin
from app.shared.enums import Importance


class Offer(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "offers"

    title: Mapped[str] = mapped_column(String(128))
    url: Mapped[str] = mapped_column(String(256))
    description: Mapped[str] = mapped_column(Text)
    requirements: Mapped[list["OfferRequirement"]] = relationship(
        back_populates="offer",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by=lambda: [OfferRequirement.importance, OfferRequirement.name],
    )


class OfferRequirement(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "offer_requirements"

    offer_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("offers.id", ondelete="CASCADE"),
        index=True,
    )
    name: Mapped[str] = mapped_column(String(64))
    importance: Mapped[Importance] = mapped_column(
        Enum(
            Importance,
            native_enum=False,
            length=32,
            values_callable=lambda enum: [member.value for member in enum],
        ),
    )
    offer: Mapped["Offer"] = relationship(back_populates="requirements")
