import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine,event
from sqlalchemy.orm import sessionmaker
from app.database import Base,get_db
from app.main import app
from app.models.resume import Resume
from app.models.interview_session import InterviewSession
from app.models.answer_evaluation import AnswerEvaluationRecord
@pytest.fixture
def test_engine(tmp_path):
    database_path=tmp_path/"test_rolefit.db"
    test_database_url=f"sqlite:///{database_path}"
    engine=create_engine(test_database_url,connect_args={"check_same_thread":False})
    @event.listens_for(engine,"connect")
    def enable_test_foreign_keys(dbapi_connection,connection_record):
        cursor=dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
@pytest.fixture
def testing_session_local(test_engine):
    return sessionmaker(autocommit=False,autoflush=False,bind=test_engine)
@pytest.fixture
def db_session(testing_session_local):
    db=testing_session_local()
    try:
        yield db
    finally:
        db.close()
@pytest.fixture
def client(testing_session_local):
    def override_get_db():
        db=testing_session_local()
        try:
            yield db
        finally:
            db.close()
    app.dependency_overrides[get_db]=override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db,None)