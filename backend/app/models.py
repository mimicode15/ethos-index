from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Brand(Base):
    __tablename__ = 'brands'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    aliases: Mapped[str] = mapped_column(String(300), default='')
    ethos_score: Mapped[int] = mapped_column(Integer)
    labor_score: Mapped[int] = mapped_column(Integer)
    material_score: Mapped[int] = mapped_column(Integer)
    transparency_score: Mapped[int] = mapped_column(Integer)
    affordability_tier: Mapped[int] = mapped_column(Integer)
    tier_note: Mapped[str] = mapped_column(Text, default='')
    category: Mapped[str] = mapped_column(String(60), default='')
    website: Mapped[str] = mapped_column(String(300), default='')
    summary_notes: Mapped[str] = mapped_column(Text, default='')
    confidence_label: Mapped[str] = mapped_column(String(40), default='Limited data')
    methodology_version: Mapped[str] = mapped_column(String(20), default='v1.0')
    reviewed_on: Mapped[str] = mapped_column(String(10), default='')
    sources: Mapped[list['BrandSource']] = relationship(
        back_populates='brand', cascade='all, delete-orphan'
    )


class BrandSource(Base):
    __tablename__ = 'brand_sources'
    id: Mapped[int] = mapped_column(primary_key=True)
    brand_id: Mapped[int] = mapped_column(ForeignKey('brands.id'))
    pillar: Mapped[str] = mapped_column(String(30))
    item: Mapped[str] = mapped_column(String(60), default='')
    claim_summary: Mapped[str] = mapped_column(Text)
    source_url: Mapped[str] = mapped_column(String(500))
    accessed_on: Mapped[str] = mapped_column(String(10), default='')
    brand: Mapped[Brand] = relationship(back_populates='sources')


class Material(Base):
    __tablename__ = 'materials'
    id: Mapped[int] = mapped_column(primary_key=True)
    fiber_name: Mapped[str] = mapped_column(String(60), unique=True)
    sustainability_weight: Mapped[int] = mapped_column(Integer)
    biodegradable: Mapped[bool] = mapped_column(Boolean, default=False)
    care_tip: Mapped[str] = mapped_column(Text, default='')


class ClosetItem(Base):
    __tablename__ = 'closet_items'
    id: Mapped[int] = mapped_column(primary_key=True)
    brand_id: Mapped[Optional[int]] = mapped_column(ForeignKey('brands.id'), nullable=True)
    brand_name_raw: Mapped[str] = mapped_column(String(120), default='')
    materials_json: Mapped[str] = mapped_column(Text, default='{}')
    country: Mapped[str] = mapped_column(String(60), default='')
    garment_type: Mapped[str] = mapped_column(String(60), default='')
    is_thrifted: Mapped[bool] = mapped_column(Boolean, default=False)
    final_ethos_score: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class FavoriteList(Base):
    __tablename__ = 'favorite_lists'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    items: Mapped[list['FavoriteListItem']] = relationship(cascade='all, delete-orphan')


class FavoriteListItem(Base):
    __tablename__ = 'favorite_list_items'
    id: Mapped[int] = mapped_column(primary_key=True)
    list_id: Mapped[int] = mapped_column(ForeignKey('favorite_lists.id'))
    brand_id: Mapped[int] = mapped_column(ForeignKey('brands.id'))