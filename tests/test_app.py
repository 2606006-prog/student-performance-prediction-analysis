import os
import tempfile

import pytest

from app import app, init_db, seed_data


@pytest.fixture()
def client():
    db_fd, db_path = tempfile.mkstemp()
    app.config.update(TESTING=True)
    import app as app_module
    original = app_module.DATABASE
    app_module.DATABASE = db_path
    with app.test_client() as client:
        with app.app_context():
            init_db()
            seed_data()
        yield client
    app_module.DATABASE = original
    os.close(db_fd)
    os.unlink(db_path)


def test_dashboard_loads(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'Student Performance Analytics' in response.data


def test_invalid_mark_is_rejected(client):
    response = client.post('/performance/add', data={
        'student_id': 'STU001', 'Mathematics': '101', 'Science': '80',
        'English': '80', 'Computer Science': '80', 'Social Science': '80', 'attendance': '80'
    }, follow_redirects=True)
    assert b'must be between 0 and 100' in response.data
