from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class SActivityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    level: int
    parent_id: int | None


class SActivityTreeNode(BaseModel):
    id: int
    name: str
    children: list[SActivityTreeNode] = Field(default_factory=list)


class SActivityCreate(BaseModel):
    name: str
    parent_id: int | None = None
    # Опционально: если передан, он должен совпадать с вычисленным уровнем от parent.
    level: int | None = None


class SActivityUpdate(BaseModel):
    name: str
    parent_id: int | None = None
    # Опционально: если передан, он должен совпадать с вычисленным уровнем от parent.
    level: int | None = None
