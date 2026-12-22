from app.extensions import db


class NewsSource(db.Model):
    __tablename__ = "news_sources"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    rss_url = db.Column(db.String(500), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    news = db.relationship("News", backref="source", lazy=True)
