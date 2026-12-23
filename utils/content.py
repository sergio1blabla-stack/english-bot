TOPICS = {
    "travel": {"title": "✈️ Travel", "words": [("airport", "аэропорт"), ("boarding pass", "посадочный талон"), ("delay", "задержка"), ("luggage", "багаж"), ("passport", "паспорт"), ("gate", "выход"), ("to book a ticket", "забронировать билет"), ("customs", "таможня")]},
    "food": {"title": "🍔 Food", "words": [("ingredient", "ингредиент"), ("recipe", "рецепт"), ("to boil", "варить"), ("to fry", "жарить"), ("spicy", "острый"), ("delicious", "вкусный"), ("dessert", "десерт"), ("bill", "счёт")]},
    "work": {"title": "💼 Work", "words": [("colleague", "коллега"), ("deadline", "срок"), ("meeting", "совещание"), ("interview", "собеседование"), ("promotion", "повышение"), ("salary", "зарплата"), ("remote work", "удалёнка"), ("skill", "навык")]},
    "emotions": {"title": "😊 Emotions", "words": [("happy", "счастливый"), ("sad", "грустный"), ("angry", "злой"), ("excited", "в восторге"), ("nervous", "нервный"), ("surprised", "удивленный"), ("proud", "гордый"), ("grateful", "благодарный")]},
    "home": {"title": "🏠 Home", "words": [("apartment", "квартира"), ("rent", "аренда"), ("furniture", "мебель"), ("to clean", "убирать"), ("neighbour", "сосед"), ("cosy", "уютный"), ("messy", "грязный")]},
    "people": {"title": "👥 People", "words": [("friendship", "дружба"), ("to get along with", "ладить"), ("reliable", "надёжный"), ("honest", "честный"), ("polite", "вежливый"), ("generous", "щедрый")]},
}

IDIOMS = {
    "daily": {"title": "🔥 Каждый день", "items": [("Break the ice", "Разрядить обстановку", "He told a joke to break the ice."), ("Under the weather", "Плохо себя чувствовать", "I’m under the weather."), ("A piece of cake", "Проще простого", "It was a piece of cake."), ("Call it a day", "Закончить на сегодня", "Let’s call it a day.")]},
    "work": {"title": "💼 Работа", "items": [("Think outside the box", "Думать нестандартно", "Think outside the box."), ("Get the ball rolling", "Начать дело", "Let’s get the ball rolling."), ("On the same page", "Быть в согласии", "Are we on the same page?")]},
    "emotions": {"title": "😄 Эмоции", "items": [("Over the moon", "На седьмом небе", "She was over the moon."), ("Keep your chin up", "Не унывать", "Keep your chin up!"), ("Blow off steam", "Выпустить пар", "I go running to blow off steam.")]},
    "spoken": {"title": "💬 Разговорные", "items": [("What’s up?", "Как дела?", "Hey, what’s up?"), ("No worries", "Без проблем", "No worries."), ("You bet", "Ещё бы", "You bet!"), ("My bad", "Моя ошибка", "My bad.")]},
}

def format_topic(key):
    t = TOPICS.get(key)
    if not t: return "Тема не найдена."
    text = f"<b>{t['title']}</b>\n\n"
    for eng, rus in t["words"]:
        text += f"• <b>{eng}</b> — {rus}\n"
    return text

def format_idioms(key):
    c = IDIOMS.get(key)
    if not c: return "Не найдено."
    text = f"<b>{c['title']}</b>\n\n"
    for phrase, meaning, example in c["items"]:
        text += f"🔹 <b>{phrase}</b>\n   {meaning}\n   <i>{example}</i>\n\n"
    return text
