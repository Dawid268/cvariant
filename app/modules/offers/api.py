import uuid

from fastapi import APIRouter, status

from app.core.db import SessionDep
from app.core.errors import error_response_docs
from app.modules.offers import service
from app.modules.offers.schemas import OfferCreate, OfferRead, OfferUpdate

router = APIRouter(prefix="/offers", tags=["offers"])


@router.get("")
async def list_offers(session: SessionDep) -> list[OfferRead]:
    offers = await service.list_offers(session)
    return [OfferRead.model_validate(offer) for offer in offers]


@router.get("/{offer_id}", responses=error_response_docs(404, 422))
async def get_offer(offer_id: uuid.UUID, session: SessionDep) -> OfferRead:
    offer = await service.get_offer(session, offer_id)
    return OfferRead.model_validate(offer)


@router.post("", status_code=status.HTTP_201_CREATED, responses=error_response_docs(422))
async def create_offer(payload: OfferCreate, session: SessionDep) -> OfferRead:
    offer = await service.create_offer(session, payload)
    return OfferRead.model_validate(offer)


@router.patch("/{offer_id}", responses=error_response_docs(404, 422))
async def update_offer(offer_id: uuid.UUID, payload: OfferUpdate, session: SessionDep) -> OfferRead:
    offer = await service.update_offer(session, offer_id, payload)
    return OfferRead.model_validate(offer)


@router.delete(
    "/{offer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=error_response_docs(404, 422),
)
async def delete_offer(offer_id: uuid.UUID, session: SessionDep) -> None:
    await service.delete_offer(session, offer_id)
