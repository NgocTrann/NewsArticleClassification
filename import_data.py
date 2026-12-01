import pandas as pd
from pymongo import MongoClient

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["NewsClassification"]

# Create collections
training_collection = db["TrainingArticles"]
testing_collection = db["TestingArticles"]

# Load datasets
train = pd.read_csv("train.csv", header=None,
                    names=["Class_ID", "Title", "Description"])

test = pd.read_csv("test.csv", header=0,
                   names=["Class_ID", "Title", "Description"])

# Define category names
categories = {
    1: "World",
    2: "Sports",
    3: "Business",
    4: "Sci/Tech"
}

# Add category column
train["Category"] = train["Class_ID"].map(categories)
test["Category"] = test["Class_ID"].map(categories)

# Add article IDs
train["Article_ID"] = range(1, len(train) + 1)
test["Article_ID"] = range(1, len(test) + 1)

# Convert DataFrames into dictionaries
training_records = train.to_dict("records")
testing_records = test.to_dict("records")

# Clear existing documents to prevent duplicate imports
training_collection.delete_many({})
testing_collection.delete_many({})

# Insert articles into MongoDB
training_collection.insert_many(training_records)
testing_collection.insert_many(testing_records)

# Verify imported documents
print("Imported articles into Mongo")

print("Training articles:",
      training_collection.count_documents({}))

print("Testing articles:",
      testing_collection.count_documents({}))

client.close()