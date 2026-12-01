import pandas as pd
import matplotlib.pyplot as plt

from clean_article import clean_text
from pymongo import MongoClient, UpdateOne
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, ConfusionMatrixDisplay

client = MongoClient("mongodb://localhost:27017/")
db = client["NewsClassification"]

# Retrieve articles 
train = pd.DataFrame(list(db["TrainingArticles"].find()))
test = pd.DataFrame(list(db["TestingArticles"].find()))

# Remove missing values and duplicates from training data
train = train.dropna(subset=["Cleaned_Text", "Class_ID"])
train = train[train["Cleaned_Text"].str.strip() != ""]
train = train.drop_duplicates(subset=["Cleaned_Text"])

print("Training articles after cleaning:", len(train))
print("Testing articles:", len(test))

X_train = train["Cleaned_Text"]
y_train = train["Class_ID"]

X_test = test["Cleaned_Text"].fillna("")
y_test = test["Class_ID"]

# TF-IDF
vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=10000
)

X_train = vectorizer.fit_transform(X_train)
X_test = vectorizer.transform(X_test)

print("\nTF-IDF transformation completed!")
print("Training matrix shape:", X_train.shape)
print("Testing matrix shape:", X_test.shape)

# Define machine learning models
models = {
    "Naive Bayes": MultinomialNB(),
    "Decision Tree": DecisionTreeClassifier(
        max_depth=50, random_state=42
    ),
    "Logistic Regression": LogisticRegression(
        max_iter=1000
    )
}

accuracies = {}
best_accuracy = -1
best_model = ""
best_predictions = None

# Train and evaluate each model
for name, model in models.items():

    print("\nTraining", name)

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    accuracies[name] = accuracy

    print("Accuracy:", round(accuracy * 100, 2), "%")

    # Identify the best model
    if accuracy > best_accuracy:
        best_accuracy = accuracy
        best_model = name
        best_predictions = predictions

print("\nBest Model:", best_model)
print("Best Accuracy:", round(best_accuracy * 100, 2), "%")

# Category names
categories = {
    1: "World",
    2: "Sports",
    3: "Business",
    4: "Sci/Tech"
}

# Store predicted categories in MongoDB
updates = []

for article_id, prediction in zip(test["_id"], best_predictions):

    updates.append(
        UpdateOne(
            {"_id": article_id},
            {"$set": {
                "Predicted_Category": categories[int(prediction)]
            }}
        )
    )

db["TestingArticles"].bulk_write(updates)

print("\nPredictions stored in MongoDB!")

# Accuracy comparison graph
plt.bar(
    list(accuracies.keys()),
    [value * 100 for value in accuracies.values()]
)

plt.title("Machine Learning Accuracy Comparison")
plt.ylabel("Accuracy (%)")
plt.ylim(0, 100)
plt.tight_layout()
plt.savefig("accuracy_comparison.png")
plt.close()
# Confusion matrix
ConfusionMatrixDisplay.from_predictions(
    y_test,
    best_predictions,
    labels=[1, 2, 3, 4],
    display_labels=["World", "Sports", "Business", "Sci/Tech"],
    cmap="Blues"
)

plt.title("Confusion Matrix - " + best_model)
plt.tight_layout()
plt.savefig("confusion_matrix.png")
plt.close()

# Test custom articles
while True:
    print("\n--- Article Classification ---")
    print("Model Used:", best_model)

    title = input("Enter the article's title: ")

    description = input("Enter the article's description: ")

    article = clean_text(title + " " + description)
    article_vector = vectorizer.transform([article])

    prediction = models[best_model].predict(article_vector)[0]

    print("Predicted Category:", categories[int(prediction)])
    break

client.close()