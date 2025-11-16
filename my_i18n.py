from flask import session

translations = {
    'en': {
        '近两天无数据': 'No data in the last two days',

    }
}

def _(text):
    lang = session.get('lang', 'zh')
    return translations.get(lang, {}).get(text, text)