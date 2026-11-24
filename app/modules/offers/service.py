import uuid
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFoundError
from app.modules.offers.models import Offer, OfferRequirement
from app.modules.offers.schemas import OfferCreate, OfferUpdate


async def list_offers(session: AsyncSession) -> Sequence[Offer]:
    query = select(Offer).order_by(Offer.created_at.desc(), Offer.id)
    result = await session.scalars(query)
    return result.all()


async def get_offer(session: AsyncSession, offer_id: uuid.UUID) -> Offer:
    offer = await session.get(Offer, offer_id, populate_existing=True)
    if offer is None:
        raise NotFoundError(f"Offer with id {offer_id} not found")
    return offer


async def create_offer(session: AsyncSession, data: OfferCreate) -> Offer:
    offer = Offer(
        title=data.title,
        url=str(data.url),
        description=data.description,
        requirements=[
            OfferRequirement(name=r.name, importance=r.importance) for r in data.requirements
        ],
    )

    session.add(offer)
    await session.flush()
    return await _reload(session, offer.id)


async def update_offer(session: AsyncSession, offer_id: uuid.UUID, data: OfferUpdate) -> Offer:
    offer = await get_offer(session, offer_id)
    changes = data.model_dump(exclude_unset=True)
    for key, value in changes.items():
        if key == "requirements":
            offer.requirements = [
                OfferRequirement(name=item["name"], importance=item["importance"]) for item in value
            ]
            continue
        if key == "url":
            setattr(offer, key, str(value))
            continue
        setattr(offer, key, value)
    await session.flush()
    return await _reload(session, offer.id)


async def delete_offer(session: AsyncSession, offer_id: uuid.UUID) -> None:
    offer = await get_offer(session, offer_id)
    await session.delete(offer)
    await session.flush()


async def _reload(session: AsyncSession, offer_id: uuid.UUID) -> Offer:
    """Re-read the offer so requirements come back in their ORDER BY order."""
    query = select(Offer).where(Offer.id == offer_id).execution_options(populate_existing=True)
    return (await session.scalars(query)).one()
