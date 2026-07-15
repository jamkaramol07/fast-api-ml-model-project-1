from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import pandas as pd
import joblib

print("Fetching California housing dataset...")
data = fetch_california_housing()

X = pd.DataFrame(data.data, columns=data.feature_names) #X stores only the feature columns
y = pd.Series(data.target, name='target')#y stores only the target variable (house prices) as a pandas Series with the name 'target'

#Explore the dataset:
print(f"Dataset shape: {X.shape}, Target shape: {y.shape}")

#Display first 5 rows of the dataset target and features:
print("First 5 rows of the features:")
print(X.head())
print("First 5 rows of the target:")
print(y.head())

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

#Model training:
model = RandomForestRegressor(n_estimators=100, random_state=42) 
#This line initializes a Random Forest Regressor model object with 
#100 trees (n_estimators=100) and a random state of 42 for reproducibility.


print("Training the model...")
model.fit(X_train, y_train) 
#model is trained on the training data (X_train and y_train) using the fit method. 
# The model learns the relationship between the features and the target variable during this step.
# The model learning is stored in the model object as model parameters and structure, which can be used for making predictions on new data.
#During the training, the model weights are updated iteratively based on the training data, and the model learns to minimize the error between its predictions and the actual target values.

#Model evaluation:
print("Evaluating the model...")
y_pred = model.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"Mean Absolute Error (MAE): {mae}")
print(f"Average error: ${mae * 1000:.2f} in house price prediction")
print(f"R-squared (R2): {r2}")

#Model saving:
#2 ways to save the model: using pickle or joblib. Joblib is more efficient for large numpy arrays, 
# which are common in machine learning models.

#using .pkl to save the model using pickle serialization
#model_filename = "house_price_model.pkl" #Use .pkl extension for pickle serialization

#Using .joblib to save the model using joblib serialization
model_filename = "house_model.joblib"  # Use .joblib extension for joblib serialization
joblib.dump(model, model_filename)
print(f"Model saved to {model_filename} in the current working directory.")

joblib.dump(list(X.columns), "house_features.joblib")
print("Feature names saved to house_features.joblib in the current working directory.")
