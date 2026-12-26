import html


def format_news_message(news):
    """Формує HTML-повідомлення для Telegram."""

    title = html.escape(
        news.translated_title or news.original_title
    )
    category = html.escape(
        news.category.name if news.category else "Без категорії"
    )
    summary = html.escape(news.ai_summary or "")
    url = html.escape(news.url, quote=True)

    message = (
        f"📰 <b>{title}</b>\n\n"
        f"📂 <b>Категорія:</b> {category}\n\n"
        f"📝 <b>Коротко:</b>\n{summary}\n\n"
    )

    if news.key_facts:
        message += "<b>Ключові факти:</b>\n"

        for fact in news.key_facts:
            message += f"• {html.escape(str(fact))}\n"

        message += "\n"

    message += f'🔗 <a href="{url}">Читати оригінал</a>'

    return message
