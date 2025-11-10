import pandas as pd
from langdetect import detect
from googletrans import Translator

# Load your CSV
df = pd.read_csv('samsungs24fe_review.csv')

# Detect language
def detect_language(text):
    try:
        return detect(text)
    except:
        return 'unknown'

df['language'] = df['Review'].apply(detect_language)

# Translate non-English to English
translator = Translator()

def translate_text(text, lang):
    if lang != 'en' and lang != 'unknown':
        try:
            return translator.translate(text, src=lang, dest='en').text
        except:
            return text
    return text

df['translated_review'] = df.apply(lambda x: translate_text(x['Review'], x['language']), axis=1)
df.to_csv('translated_reviews.csv', index=False)
