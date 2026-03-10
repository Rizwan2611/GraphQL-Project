from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker
from models import Base

import os

basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'hotel_booking.sqlite')

engine = create_engine(f'sqlite:///{db_path}', connect_args={'check_same_thread': False})
db_session = scoped_session(sessionmaker(autocommit=False,
                                         autoflush=False,
                                         bind=engine))

def init_db():
    Base.metadata.create_all(bind=engine)
