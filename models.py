from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date, Enum as SQLAlchemyEnum, Table, Boolean
from sqlalchemy.orm import declarative_base, relationship
import enum

Base = declarative_base()

class RoomType(enum.Enum):
    standard = "standard"
    deluxe = "deluxe"
    suite = "suite"

class ReservationStatus(enum.Enum):
    confirmed = "confirmed"
    checked_in = "checked_in"
    checked_out = "checked_out"
    cancelled = "cancelled"

hotel_amenity = Table('hotel_amenity', Base.metadata,
    Column('hotel_id', Integer, ForeignKey('hotel.id')),
    Column('amenity_id', Integer, ForeignKey('amenity.id'))
)

class Hotel(Base):
    __tablename__ = 'hotel'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    address = Column(String)
    star_rating = Column(Float)
    
    amenities = relationship("Amenity", secondary=hotel_amenity, back_populates="hotels")
    rooms = relationship("Room", back_populates="hotel")

class Amenity(Base):
    __tablename__ = 'amenity'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    description = Column(String)
    
    hotels = relationship("Hotel", secondary=hotel_amenity, back_populates="amenities")

class Room(Base):
    __tablename__ = 'room'
    id = Column(Integer, primary_key=True)
    hotel_id = Column(Integer, ForeignKey('hotel.id'))
    room_number = Column(String)
    room_type = Column(SQLAlchemyEnum(RoomType))
    price_per_night = Column(Float)
    max_occupancy = Column(Integer)
    available = Column(Boolean, default=True)
    
    hotel = relationship("Hotel", back_populates="rooms")
    reservations = relationship("Reservation", back_populates="room")

class Guest(Base):
    __tablename__ = 'guest'
    id = Column(Integer, primary_key=True)
    first_name = Column(String)
    last_name = Column(String)
    email = Column(String)
    phone = Column(String)
    id_proof = Column(String)
    
    reservations = relationship("Reservation", back_populates="guest")

class Reservation(Base):
    __tablename__ = 'reservation'
    id = Column(Integer, primary_key=True)
    room_id = Column(Integer, ForeignKey('room.id'))
    guest_id = Column(Integer, ForeignKey('guest.id'))
    check_in_date = Column(Date)
    check_out_date = Column(Date)
    total_price = Column(Float)
    status = Column(SQLAlchemyEnum(ReservationStatus), default=ReservationStatus.confirmed)
    
    room = relationship("Room", back_populates="reservations")
    guest = relationship("Guest", back_populates="reservations")
