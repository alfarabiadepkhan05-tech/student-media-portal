import os
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

db = SQLAlchemy()

class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)

class News(db.Model):
    __tablename__ = "news"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), nullable=False, default="Student Editor")
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    category = db.relationship("Category", backref="news")

class Comment(db.Model):
    __tablename__ = "comments"
    id = db.Column(db.Integer, primary_key=True)
    news_id = db.Column(db.Integer, db.ForeignKey("news.id"), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    approved = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)

def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL", "sqlite:///student_media.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    if test_config:
        app.config.update(test_config)
    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.get("/")
    def index():
        return jsonify({
            "project": "Student Media Portal",
            "message": "Student news portal API is running",
            "endpoints": ["/health", "/api/categories", "/api/news"]
        })

    @app.get("/health")
    def health():
        try:
            db.session.execute(text("SELECT 1"))
            return jsonify({"status": "healthy", "database": "connected"}), 200
        except OperationalError:
            db.session.rollback()
            return jsonify({"status": "unhealthy", "database": "disconnected"}), 503

    @app.get("/api/categories")
    def get_categories():
        return jsonify([{"id": c.id, "name": c.name} for c in Category.query.order_by(Category.id).all()])

    @app.post("/api/categories")
    def add_category():
        data = request.get_json(silent=True) or {}
        name = (data.get("name") or "").strip()
        if not name:
            return jsonify({"error": "name is required"}), 400
        if Category.query.filter_by(name=name).first():
            return jsonify({"error": "category already exists"}), 409
        item = Category(name=name)
        db.session.add(item)
        db.session.commit()
        return jsonify({"id": item.id, "name": item.name}), 201

    @app.get("/api/news")
    def get_news():
        items = News.query.order_by(News.id.desc()).all()
        return jsonify([{
            "id": n.id, "title": n.title, "content": n.content,
            "author": n.author, "category": n.category.name,
            "category_id": n.category_id
        } for n in items])

    @app.post("/api/news")
    def add_news():
        data = request.get_json(silent=True) or {}
        title = (data.get("title") or "").strip()
        content = (data.get("content") or "").strip()
        author = (data.get("author") or "Student Editor").strip()
        category_id = data.get("category_id")
        if not title or not content or not category_id:
            return jsonify({"error": "title, content and category_id are required"}), 400
        category = db.session.get(Category, category_id)
        if not category:
            return jsonify({"error": "category not found"}), 404
        item = News(title=title, content=content, author=author, category_id=category.id)
        db.session.add(item)
        db.session.commit()
        return jsonify({"id": item.id, "title": item.title}), 201

    @app.get("/api/news/<int:news_id>/comments")
    def get_comments(news_id):
        if not db.session.get(News, news_id):
            return jsonify({"error": "news not found"}), 404
        items = Comment.query.filter_by(news_id=news_id, approved=True).order_by(Comment.id).all()
        return jsonify([{"id": c.id, "author": c.author, "content": c.content} for c in items])

    @app.post("/api/news/<int:news_id>/comments")
    def add_comment(news_id):
        if not db.session.get(News, news_id):
            return jsonify({"error": "news not found"}), 404
        data = request.get_json(silent=True) or {}
        author = (data.get("author") or "").strip()
        content = (data.get("content") or "").strip()
        if not author or not content:
            return jsonify({"error": "author and content are required"}), 400
        item = Comment(news_id=news_id, author=author, content=content, approved=False)
        db.session.add(item)
        db.session.commit()
        return jsonify({"id": item.id, "status": "pending moderation"}), 201

    @app.post("/api/comments/<int:comment_id>/moderate")
    def moderate_comment(comment_id):
        item = db.session.get(Comment, comment_id)
        if not item:
            return jsonify({"error": "comment not found"}), 404
        data = request.get_json(silent=True) or {}
        item.approved = bool(data.get("approved", False))
        db.session.commit()
        return jsonify({"id": item.id, "approved": item.approved})

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
