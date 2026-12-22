from app.extensions import db


class NewsCategory(db.Model):
    __tablename__ = "news_categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

    news = db.relationship("News", backref="category", lazy=True)
