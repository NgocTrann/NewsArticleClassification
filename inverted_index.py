from pymongo import MongoClient, TEXT

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["NewsClassification"]

training = db["TrainingArticles"]
testing = db["TestingArticles"]

# Create text indexes
training.create_index([("Cleaned_Text", TEXT)])
testing.create_index([("Cleaned_Text", TEXT)])

print("Inverted indexes successfully created!")

# Test keyword search
keyword = "Science"

results = training.find(
    {"$text": {"$search": keyword}}
).limit(5)

# Display search results
print("\n Find article with the keyword:", keyword)

for article in results:
    print("Title:", article["Title"])
    print("Category:", article["Category"])
    print()

# Display total matching articles
count = training.count_documents(
    {"$text": {"$search": keyword}}
)

print("Total matching articles:", count)

client.close()