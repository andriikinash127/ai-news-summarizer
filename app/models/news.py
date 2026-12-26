from app.extensions import db


class News(db.Model):
    __tablename__ = "news"

    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(
        db.Integer,
        db.ForeignKey("news_sources.id"),
        nullable=False,
    )
    category_id = db.Column(
        db.Integer,
        db.ForeignKey("news_categories.id"),
        nullable=True,
    )
    original_title = db.Column(db.String(500), nullable=False)
    translated_title = db.Column(db.String(500), nullable=True)
    importance_score = db.Column(db.Integer, nullable=True)
    url = db.Column(db.String(1000), unique=True, nullable=False)
    original_text = db.Column(db.Text, nullable=False)
    ai_summary = db.Column(db.Text, nullable=True)
    key_facts = db.Column(db.JSON, nullable=True)
    published_at = db.Column(db.DateTime(timezone=True), nullable=True)
    publication = db.relationship(
        "Publication",
        backref="news",
        uselist=False,
        lazy=True,
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    status = db.Column(db.String(30), default="pending", nullable=False)
