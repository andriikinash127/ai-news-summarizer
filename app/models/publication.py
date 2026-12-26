from app.extensions import db


class Publication(db.Model):
    __tablename__ = "publications"

    id = db.Column(db.Integer, primary_key=True)
    news_id = db.Column(
        db.Integer,
        db.ForeignKey("news.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    telegram_message_id = db.Column(db.BigInteger, nullable=True)
    published_at = db.Column(db.DateTime(timezone=True), nullable=True)
    status = db.Column(db.String(30), default="pending", nullable=False)
