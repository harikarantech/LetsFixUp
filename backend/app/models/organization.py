from sqlalchemy import Column, DateTime, ForeignKey, JSON, String, Text
from sqlalchemy.orm import relationship
from app.db.base import Base
from app.models.user import new_uuid, utcnow


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(String(36), primary_key=True, default=new_uuid)
    name = Column(String(200), nullable=False)
    organization_type = Column(String(64), nullable=False, default="municipal_corporation")
    status = Column(String(32), nullable=False, default="active")
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    memberships = relationship("Membership", back_populates="organization", cascade="all, delete-orphan")
    departments = relationship("Department", back_populates="organization", cascade="all, delete-orphan")
    service_areas = relationship("ServiceArea", back_populates="organization", cascade="all, delete-orphan")


class ServiceArea(Base):
    __tablename__ = "service_areas"

    id = Column(String(36), primary_key=True, default=new_uuid)
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    ward_code = Column(String(64), nullable=True)
    boundary_geojson = Column(JSON, nullable=True)
    boundary_wkt = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    organization = relationship("Organization", back_populates="service_areas")
