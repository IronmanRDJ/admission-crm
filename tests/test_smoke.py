import os, tempfile
import pytest
from app.main import app, init_db

@pytest.fixture
def client(monkeypatch):
    fd, path = tempfile.mkstemp(); os.close(fd)
    monkeypatch.setenv('DATABASE_PATH', path)
    # app module captured DB_PATH at import; set it explicitly for this test.
    import app.main as main
    monkeypatch.setattr(main, 'DB_PATH', path)
    init_db()
    app.config.update(TESTING=True, SECRET_KEY='test-secret')
    with app.test_client() as client:
        yield client
    os.unlink(path)

def test_login_and_dashboard(client):
    response = client.post('/login', data={'username':'admin','password':'ChangeMe123!'}, follow_redirects=True)
    assert response.status_code == 200
    assert b'Overview' in response.data
    assert b'Total enquiries' in response.data

def test_leads_page_requires_login(client):
    response = client.get('/leads')
    assert response.status_code == 302

def test_create_lead(client):
    client.post('/login', data={'username':'admin','password':'ChangeMe123!'})
    response = client.post('/leads/new', data={
      'full_name':'Test Applicant','phone':'9999999999','course':'Computer Engineering',
      'source':'Website','status':'New Enquiry'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Test Applicant' in response.data
