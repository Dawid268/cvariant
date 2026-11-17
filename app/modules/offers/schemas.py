import uuid
from datetime import datetime
from typing import Annotated

from pydantic import Field, HttpUrl, StringConstraints, UrlConstraints

from app.core.schemas import CamelInputModel, CamelModel
from app.shared.enums import Importance

OfferTitle = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=128)]
OfferText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20000)]
RequirementName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)
]
OfferUrl = Annotated[HttpUrl, UrlConstraints(max_length=256)]


class OfferRequirementRead(CamelModel):
    id: uuid.UUID
    name: str
    importance: Importance


class OfferRead(CamelModel):
    id: uuid.UUID
    title: str
    url: str
    description: str
    requirements: list[OfferRequirementRead]
    created_at: datetime


class OfferRequirementCreate(CamelInputModel):
    name: RequirementName
    importance: Importance


class OfferCreate(CamelInputModel):
    title: OfferTitle
    url: OfferUrl
    description: OfferText
    requirements: list[OfferRequirementCreate] = Field(default_factory=list, max_length=50)
