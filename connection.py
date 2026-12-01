from pymongo import MongoClient

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/",
                     serverSelectionTimeoutMS=5000)

# Test connection
client.admin.command("ping")

# Select database
db = client["NewsClassification"]

print("Connected to MongoDB")