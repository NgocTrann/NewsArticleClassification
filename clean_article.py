import re
import html
from pymongo import MongoClient, UpdateOne

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["NewsClassification"]

# Text cleaning function
def clean_text(text):
    text = html.unescape(str(text))
    text = text.lower()
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

# Process each collection
def preprocess(collection):
    updates = []

    for article in collection.find():

        # Combine title and description
        text = article["Title"] + " " + article["Description"]

        # Clean the text
        cleaned = clean_text(text)

        # Prepare database update
        updates.append(
            UpdateOne(
                {"_id": article["_id"]},
                {"$set": {"Cleaned_Text": cleaned}}
            )
        )

        # Update in batches
        if len(updates) >= 1000:
            collection.bulk_write(updates)
            updates = []

    # Update remaining documents
    if updates:
        collection.bulk_write(updates)

    print(collection.name, "Cleaned!")
    print("Amount of cleaned articles:",
          collection.count_documents({"Cleaned_Text": {"$exists": True}}))

# Process both datasets
preprocess(db["TrainingArticles"])
preprocess(db["TestingArticles"])

client.close()