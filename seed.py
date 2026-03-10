from models import Hotel, Room, Guest, Amenity, RoomType
from db import init_db, db_session
import os

def seed():
    # Remove existing db to start fresh
    basedir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(basedir, 'hotel_booking.sqlite')
    if os.path.exists(db_path):
        os.remove(db_path)
        
    init_db()

    pool = Amenity(name="Pool", description="Large outdoor pool")
    wifi = Amenity(name="Free WiFi", description="High-speed internet")
    gym = Amenity(name="Gym", description="Fitness center")

    hotel = Hotel(
        name="Grand Azure Hotel",
        address="123 Resort Blvd, Seaside",
        star_rating=5.0
    )
    hotel.amenities.extend([pool, wifi, gym])

    hotel2 = Hotel(
        name="Budget Inn",
        address="445 Main St, Downtown",
        star_rating=3.0
    )
    hotel2.amenities.extend([wifi])

    r1 = Room(room_number="101", room_type=RoomType.standard, price_per_night=100.0, max_occupancy=2, hotel=hotel)
    r2 = Room(room_number="102", room_type=RoomType.deluxe, price_per_night=200.0, max_occupancy=3, hotel=hotel)
    r3 = Room(room_number="201", room_type=RoomType.suite, price_per_night=500.0, max_occupancy=4, hotel=hotel)
    r4 = Room(room_number="B1", room_type=RoomType.standard, price_per_night=50.0, max_occupancy=2, hotel=hotel2)

    guest = Guest(
        first_name="John",
        last_name="Doe",
        email="john.doe@example.com",
        phone="555-1234",
        id_proof="PASSPORT-XYZ123"
    )

    db_session.add_all([pool, wifi, gym, hotel, hotel2, r1, r2, r3, r4, guest])
    db_session.commit()
    print("Database seeded!")

if __name__ == '__main__':
    seed()
