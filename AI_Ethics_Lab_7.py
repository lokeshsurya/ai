# LAB 7: Identification and Detection of Spurious Correlations


# STEP 1: Install SHAP 
# !pip install -q shap

# STEP 2: Import libraries
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import shap

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

print("Libraries imported successfully!")

# STEP 3: Create a synthetic training dataset

np.random.seed(42)

n_train = 2000
y_train = np.random.randint(0, 2, n_train)

study_hours_train = (
    y_train * 2 + np.random.normal(0, 1.2, n_train)
)
lucky_number_train = (
    y_train * 2 + np.random.normal(0, 0.2, n_train)
)

train_data = pd.DataFrame({
    "Study_Hours": study_hours_train,
    "Lucky_Number": lucky_number_train,
    "Pass": y_train
})

print("\\nTraining dataset:")
print(train_data.head())
print("Training shape:", train_data.shape)

# STEP 4: Create a test dataset with the spurious relationship removed
n_test = 1000
y_test = np.random.randint(0, 2, n_test)

study_hours_test = (
    y_test * 2 + np.random.normal(0, 1.2, n_test)
)
lucky_number_test = np.random.normal(0, 1, n_test)

test_data = pd.DataFrame({
    "Study_Hours": study_hours_test,
    "Lucky_Number": lucky_number_test,
    "Pass": y_test
})

print("\\nTesting dataset:")
print(test_data.head())
print("Testing shape:", test_data.shape)

# STEP 5: Check correlations
print("\\nTraining correlations:")
print(train_data.corr().round(3))

print("\\nTesting correlations:")
print(test_data.corr().round(3))

# STEP 6: Visualize correlation matrices
plt.figure(figsize=(7, 5))
sns.heatmap(train_data.corr(), annot=True, cmap="coolwarm", fmt=".2f")
plt.title("Correlation Matrix - Training Data")
plt.tight_layout()
plt.show()

plt.figure(figsize=(7, 5))
sns.heatmap(test_data.corr(), annot=True, cmap="coolwarm", fmt=".2f")
plt.title("Correlation Matrix - Testing Data")
plt.tight_layout()
plt.show()

# STEP 7: Separate input features and target
X_train = train_data[["Study_Hours", "Lucky_Number"]]
y_train = train_data["Pass"]

X_test = test_data[["Study_Hours", "Lucky_Number"]]
y_test = test_data["Pass"]

# STEP 8: Train Logistic Regression
model = LogisticRegression()
model.fit(X_train, y_train)
print("\\nLogistic Regression model trained successfully!")

# STEP 9: Evaluate on training and test datasets
train_predictions = model.predict(X_train)
test_predictions = model.predict(X_test)

train_accuracy = accuracy_score(y_train, train_predictions)
test_accuracy = accuracy_score(y_test, test_predictions)

print("\\nTraining accuracy:", round(train_accuracy * 100, 2), "%")
print("Testing accuracy:", round(test_accuracy * 100, 2), "%")
print("\\nClassification report on test data:")
print(classification_report(y_test, test_predictions, zero_division=0))

# STEP 10: Explain the trained model with SHAP
explainer = shap.LinearExplainer(model, X_train)
shap_values = explainer(X_test)

print("\\nSHAP values calculated successfully!")

# STEP 11: Global SHAP feature importance
shap.plots.bar(shap_values, show=False)
plt.title("Global Feature Importance - SHAP")
plt.tight_layout()
plt.show()

# STEP 12: SHAP beeswarm summary plot
shap.plots.beeswarm(shap_values, show=False)
plt.title("SHAP Summary Plot")
plt.tight_layout()
plt.show()

# STEP 13: Compare mean absolute SHAP importance numerically
importance = pd.DataFrame({
    "Feature": X_test.columns,
    "Mean_Absolute_SHAP": np.abs(shap_values.values).mean(axis=0)
}).sort_values("Mean_Absolute_SHAP", ascending=False)

print("\\nSHAP feature importance:")
print(importance.to_string(index=False))

plt.figure(figsize=(7, 4))
sns.barplot(data=importance, x="Mean_Absolute_SHAP", y="Feature")
plt.title("Mean Absolute SHAP Importance")
plt.xlabel("Mean absolute SHAP value")
plt.ylabel("Feature")
plt.tight_layout()
plt.show()

# STEP 14: Retrain without the suspected spurious feature
X_train_clean = train_data[["Study_Hours"]]
X_test_clean = test_data[["Study_Hours"]]

clean_model = LogisticRegression()
clean_model.fit(X_train_clean, y_train)

clean_predictions = clean_model.predict(X_test_clean)
clean_accuracy = accuracy_score(y_test, clean_predictions)

print("\\nTesting accuracy with both features:",
      round(test_accuracy * 100, 2), "%")
print("Testing accuracy with Study_Hours only:",
      round(clean_accuracy * 100, 2), "%")

# STEP 15: Final comparison
comparison = pd.DataFrame({
    "Model": [
        "Study Hours + Lucky Number",
        "Study Hours only"
    ],
    "Testing Accuracy (%)": [
        test_accuracy * 100,
        clean_accuracy * 100
    ]
})

print("\\nFinal model comparison:")
print(comparison.round(2).to_string(index=False))

print("\\nLAB 7 COMPLETED")
print("Interpretation: Lucky_Number was deliberately made predictive in")
print("training data but unrelated to the outcome in test data. SHAP helps")
print("show how the trained model used the available features. This is a")
print("controlled demonstration, not proof of causation in real-world data.")
