# pos_tagging.py
import pandas as pd
import nltk
from collections import Counter
import sys

sys.stdout.reconfigure(encoding="utf-8")

# Try downloading both possible taggers (old/new)
nltk.download("punkt")
nltk.download("averaged_perceptron_tagger", quiet=True)
nltk.download("averaged_perceptron_tagger_eng", quiet=True)

input_file = "cleaned_reviews.csv"
output_file = "pos_tagged_reviews.csv"

print("Loading dataset...")
df = pd.read_csv(input_file)

if "cleaned_review" not in df.columns:
    raise ValueError("Column 'cleaned_review' not found in the CSV file.")

print("Running POS tagging...")

def get_pos_tags(text: str):
    tokens = nltk.word_tokenize(str(text))
    # Explicitly specify language to avoid version mismatch
    try:
        return nltk.pos_tag(tokens, lang="eng")
    except LookupError:
        nltk.download("averaged_perceptron_tagger_eng")
        return nltk.pos_tag(tokens, lang="eng")

df["pos_tags"] = df["cleaned_review"].apply(get_pos_tags)

all_tags = [tag for review in df["pos_tags"] for _, tag in review]
tag_counts = Counter(all_tags)

print("\nTop 10 most common POS tags:")
for tag, count in tag_counts.most_common(10):
    print(f"{tag}: {count}")

df.to_csv(output_file, index=False, encoding="utf-8")
print(f"\nPOS tagging complete. Results saved to {output_file}")
