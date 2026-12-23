import aiohttp
from urllib.parse import quote

async def translate_to_russian(word: str):
    try:
        url = f"https://api.mymemory.translated.net/get?q={quote(word)}&langpair=en|ru"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=8)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    t = data.get("responseData", {}).get("translatedText")
                    if t and t.lower() != word.lower():
                        return t
    except:
        pass
    return None

async def lookup_word(word: str):
    word = word.strip().lower()
    result = {"word": word, "phonetic": None, "translation_ru": None, "meanings": [], "error": None}
    result["translation_ru"] = await translate_to_russian(word)
    try:
        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{quote(word)}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=8)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if data:
                        entry = data[0]
                        result["phonetic"] = entry.get("phonetic")
                        for m in entry.get("meanings", [])[:2]:
                            defs = []
                            for d in m.get("definitions", [])[:2]:
                                defs.append({"definition": d.get("definition"), "example": d.get("example")})
                            result["meanings"].append({"partOfSpeech": m.get("partOfSpeech"), "definitions": defs})
                elif resp.status == 404:
                    result["error"] = "not_found"
    except:
        result["error"] = "network_error"
    return result

def format_lookup_result(data):
    if data.get("error") == "not_found" and not data.get("translation_ru"):
        return f"❌ Слово <b>{data['word']}</b> не найдено."
    text = f"🔍 <b>{data['word']}</b>\n"
    if data.get("phonetic"):
        text += f"<i>{data['phonetic']}</i>\n"
    if data.get("translation_ru"):
        text += f"\n🇷🇺 <b>{data['translation_ru']}</b>\n"
    for m in data.get("meanings", []):
        text += f"\n<b>{m['partOfSpeech']}</b>\n"
        for d in m["definitions"]:
            text += f"• {d['definition']}\n"
            if d.get("example"):
                text += f"  <i>{d['example']}</i>\n"
    return text.strip()
