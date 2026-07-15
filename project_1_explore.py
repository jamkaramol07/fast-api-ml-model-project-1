from sklearn.datasets import fetch_california_housing
import pandas as pd


data = fetch_california_housing()

#data and target are numpy arrays. Convert them to pandas DataFrame and Series for easier exploration and analysis.
#Both features data and target are stored serapately in the dataset object. The data attribute contains the features, 
# and the target attribute contains the target variable (house prices).
df = pd.DataFrame(data.data, columns=data.feature_names)

df["Price"] = data.target
print("Shape of the dataset:", df.shape)

print("First 5 rows of the dataset:")
print(df.head())

#Display dataset stats:
print("Dataset statistics:")
print(df.describe())

#Explore the dataset:
X = df.drop("Price", axis=1)
y = df["Price"]
print(f"Dataset shape: {X.shape}, Target shape: {y.shape}")

#Display first 5 rows of the dataset target and features:
print("First 5 rows of the features:")
print(X.head())
print("First 5 rows of the target:")
print(y.head())