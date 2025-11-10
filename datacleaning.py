# clean_reviews.py

import re
import nltk
import pandas as pd
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# Download required NLTK resources (only the first time)
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('wordnet')

# Load your CSV file
# Make sure the file is in the same folder as this script or provide full path
input_file = 'translated_reviews.csv'   # Change filename if needed
output_file = 'cleaned_reviews.csv'

print("🔹 Loading dataset...")
df = pd.read_csv(input_file)

# Initialize tools
lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))

# Define cleaning function
def clean_text(text):
    text = str(text).lower()

    # Remove "(Attached photos...)" or similar patterns
    text = re.sub(r'\(attached photos?[^\)]*\)', '', text)

    # Remove emojis and symbols
    emoji_pattern = re.compile("["
                               u"\U0001F600-\U0001F64F"  # emoticons
                               u"\U0001F300-\U0001F5FF"  # symbols & pictographs
                               u"\U0001F680-\U0001F6FF"  # transport & map
                               u"\U0001F1E0-\U0001F1FF"  # flags
                               u"\U00002702-\U000027B0"
                               u"\U000024C2-\U0001F251"
                               "]+", flags=re.UNICODE)
    text = emoji_pattern.sub(r'', text)

    # Remove HTML tags and URLs
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'http\S+|www\S+', '', text)

    # Remove non-alphabetic characters
    text = re.sub(r'[^a-z\s]', ' ', text)

    # Tokenize
    tokens = nltk.word_tokenize(text)

    # Remove stopwords and lemmatize
    tokens = [lemmatizer.lemmatize(word) for word in tokens if word not in stop_words]

    # Join cleaned tokens
    return ' '.join(tokens)

print("🧹 Cleaning reviews... (this may take a few seconds)")
df['cleaned_review'] = df['translated_review'].apply(clean_text)

# Remove duplicates and very short reviews
df = df.drop_duplicates(subset=['cleaned_review'])
df = df[df['cleaned_review'].str.split().str.len() > 3]

# Save cleaned data
df.to_csv(output_file, index=False, encoding='utf-8')
print(f"✅ Cleaning complete! Saved to '{output_file}'")
