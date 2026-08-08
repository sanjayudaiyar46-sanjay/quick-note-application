import json

import pytest

from app import app


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def test_home_page_loads(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'Quick Note' in response.data


def test_create_note_and_fetch_all(client):
    payload = {'title': 'Test Note', 'content': 'This is a test note.'}
    create_response = client.post('/api/notes', data=json.dumps(payload), content_type='application/json')
    assert create_response.status_code == 201
    data = create_response.get_json()
    assert data['title'] == 'Test Note'
    assert data['content'] == 'This is a test note.'

    list_response = client.get('/api/notes')
    assert list_response.status_code == 200
    notes = list_response.get_json()
    assert any(note['title'] == 'Test Note' for note in notes)
