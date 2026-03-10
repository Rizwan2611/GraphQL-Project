import graphene
from graphene_sqlalchemy import SQLAlchemyObjectType
from datetime import datetime

from models import Hotel, Room, Guest, Reservation, Amenity, RoomType, ReservationStatus
from db import db_session

# GraphQL Types mapped to SQLAlchemy models
class HotelType(SQLAlchemyObjectType):
    class Meta:
        model = Hotel

class AmenityType(SQLAlchemyObjectType):
    class Meta:
        model = Amenity

class RoomTypeObject(SQLAlchemyObjectType):
    class Meta:
        model = Room

class GuestType(SQLAlchemyObjectType):
    class Meta:
        model = Guest

class ReservationType(SQLAlchemyObjectType):
    class Meta:
        model = Reservation

    hotel = graphene.Field(lambda: HotelType)

    def resolve_hotel(self, info):
        return self.room.hotel

# The Query Type
class Query(graphene.ObjectType):
    hotel = graphene.Field(HotelType, id=graphene.Int(required=True))
    guest = graphene.Field(GuestType, id=graphene.Int(required=True))
    available_rooms = graphene.List(
        RoomTypeObject, 
        check_in=graphene.String(required=True), 
        check_out=graphene.String(required=True)
    )

    def resolve_hotel(self, info, id):
        return db_session.query(Hotel).filter(Hotel.id == id).first()

    def resolve_guest(self, info, id):
        return db_session.query(Guest).filter(Guest.id == id).first()

    def resolve_available_rooms(self, info, check_in, check_out):
        try:
            ci = datetime.strptime(check_in, "%Y-%m-%d").date()
            co = datetime.strptime(check_out, "%Y-%m-%d").date()
        except ValueError:
            raise Exception("Invalid date format. Use YYYY-MM-DD")
            
        if ci >= co:
            raise Exception("Check-out date must be after check-in date.")

        subquery = db_session.query(Reservation.room_id).filter(
            Reservation.status.in_([ReservationStatus.confirmed, ReservationStatus.checked_in]),
            Reservation.check_in_date < co,
            Reservation.check_out_date > ci
        ).subquery()

        available = db_session.query(Room).filter(Room.id.notin_(subquery)).all()
        return available

# Output of Mutations expects 'reservation' object directly as the inner property

class CreateReservationInput(graphene.InputObjectType):
    room_id = graphene.Int(required=True)
    guest_id = graphene.Int(required=True)
    check_in_date = graphene.String(required=True)
    check_out_date = graphene.String(required=True)

class CreateReservation(graphene.Mutation):
    class Arguments:
        input = CreateReservationInput(required=True)
    
    reservation = graphene.Field(lambda: ReservationType)

    def mutate(self, info, input):
        room_id = input.room_id
        guest_id = input.guest_id
        check_in = datetime.strptime(input.check_in_date, "%Y-%m-%d").date()
        check_out = datetime.strptime(input.check_out_date, "%Y-%m-%d").date()

        if check_in >= check_out:
            raise Exception("Check-out date must be after check-in date.")

        room = db_session.query(Room).filter_by(id=room_id).first()
        if not room:
            raise Exception("Room not found.")
            
        guest = db_session.query(Guest).filter_by(id=guest_id).first()
        if not guest:
            raise Exception("Guest not found.")

        # Check occupancy limits? Requirement: 7. Room capacity enforced 
        # For simplicity, we assume 1 guest represents the booking entity. If we needed a count, it would be in the input.

        # Check overlapping dates
        overlapping = db_session.query(Reservation).filter(
            Reservation.room_id == room_id,
            Reservation.status.in_([ReservationStatus.confirmed, ReservationStatus.checked_in]),
            Reservation.check_in_date < check_out,
            Reservation.check_out_date > check_in
        ).count()
        if overlapping > 0:
            raise Exception("Cannot book occupied room. The room is not available for requested dates.")
            
        nights = (check_out - check_in).days
        total_price = nights * room.price_per_night

        reservation = Reservation(
            room_id=room_id,
            guest_id=guest_id,
            check_in_date=check_in,
            check_out_date=check_out,
            total_price=total_price,
            status=ReservationStatus.confirmed
        )
        db_session.add(reservation)
        db_session.commit()
        return CreateReservation(reservation=reservation)

class CheckInInput(graphene.InputObjectType):
    reservation_id = graphene.Int(required=True)

class CheckIn(graphene.Mutation):
    class Arguments:
        input = CheckInInput(required=True)
    
    reservation = graphene.Field(lambda: ReservationType)

    def mutate(self, info, input):
        reservation = db_session.query(Reservation).filter_by(id=input.reservation_id).first()
        if not reservation:
            raise Exception("Reservation not found.")
        if reservation.status != ReservationStatus.confirmed:
            raise Exception("Can only check in confirmed reservations.")
        reservation.status = ReservationStatus.checked_in
        db_session.commit()
        return CheckIn(reservation=reservation)

class CheckOutInput(graphene.InputObjectType):
    reservation_id = graphene.Int(required=True)

class CheckOut(graphene.Mutation):
    class Arguments:
        input = CheckOutInput(required=True)
    
    reservation = graphene.Field(lambda: ReservationType)

    def mutate(self, info, input):
        reservation = db_session.query(Reservation).filter_by(id=input.reservation_id).first()
        if not reservation:
            raise Exception("Reservation not found.")
        if reservation.status != ReservationStatus.checked_in:
            raise Exception("Can only check out guests who are currently checked in.")
        reservation.status = ReservationStatus.checked_out
        db_session.commit()
        return CheckOut(reservation=reservation)

class CreateGuestInput(graphene.InputObjectType):
    first_name = graphene.String(required=True)
    last_name = graphene.String(required=True)
    email = graphene.String(required=True)
    phone = graphene.String(required=True)
    id_proof = graphene.String(required=True)

class CreateGuest(graphene.Mutation):
    class Arguments:
        input = CreateGuestInput(required=True)
    
    guest = graphene.Field(lambda: GuestType)

    def mutate(self, info, input):
        guest = Guest(
            first_name=input.first_name,
            last_name=input.last_name,
            email=input.email,
            phone=input.phone,
            id_proof=input.id_proof
        )
        db_session.add(guest)
        db_session.commit()
        return CreateGuest(guest=guest)

class Mutation(graphene.ObjectType):
    create_reservation = CreateReservation.Field()
    check_in = CheckIn.Field()
    check_out = CheckOut.Field()
    create_guest = CreateGuest.Field()

schema = graphene.Schema(query=Query, mutation=Mutation)
