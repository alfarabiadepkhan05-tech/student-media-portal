import pytest
from app import create_app, db

@pytest.fixture()
def client(tmp_path):
    database_file = tmp_path / "test.db"
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_file}",
    })
    with app.test_client() as client:
        yield client
    with app.app_context():
        db.drop_all()

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"

def test_category_and_news_creation(client):
    category = client.post("/api/categories", json={"name": "Campus"})
    assert category.status_code == 201
    news = client.post("/api/news", json={
        "title": "Welcome week",
        "content": "The semester has started.",
        "author": "Editorial team",
        "category_id": category.json["id"]
    })
    assert news.status_code == 201
    assert client.get("/api/news").json[0]["title"] == "Welcome week"

def test_comment_moderation(client):
    category = client.post("/api/categories", json={"name": "Events"})
    news = client.post("/api/news", json={
        "title": "Student event", "content": "Details", "category_id": category.json["id"]
    })
    comment = client.post(f"/api/news/{news.json['id']}/comments", json={
        "author": "Student", "content": "Great news!"
    })
    assert comment.status_code == 201
    assert client.get(f"/api/news/{news.json['id']}/comments").json == []
    moderated = client.post(f"/api/comments/{comment.json['id']}/moderate", json={"approved": True})
    assert moderated.json["approved"] is True
    assert len(client.get(f"/api/news/{news.json['id']}/comments").json) == 1
