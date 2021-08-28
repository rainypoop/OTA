from src.orm.db_setup import DBSession


def get_db():
    db = DBSession()
    try:
        yield db
    finally:
        db.close()
