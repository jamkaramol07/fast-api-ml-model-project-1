import io
import joblib
import pandas as pd
import os
from io import BytesIO
import boto3
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import logging
from pathlib import Path




app = FastAPI()  # Creates a FastAPI application instance

# Set up logging configuration:
logging.basicConfig(level=logging.INFO) #This line configures the logging module to log messages with a severity level of INFO or higher. It sets the default logging level for the application, allowing you to see informational messages, warnings, errors, and critical messages in the console or log files.
logger = logging.getLogger("app") #This line creates a logger instance named "app" using the logging.getLogger() function. The logger instance is used to log messages specific to this application, allowing you to differentiate logs from different parts of your code or different modules.

BASE_DIR = Path(__file__).resolve().parent #This line gets the absolute path of the current file (__file__) and resolves it to its canonical form.
FRONTEND_DIR = BASE_DIR / "frontend" #This line constructs the path to the "frontend" directory by joining the BASE_DIR with the "frontend" subdirectory. The / operator is used to concatenate paths in a platform-independent way.

logger.info(f"BASE_DIR: {BASE_DIR}, FRONTEND_DIR: {FRONTEND_DIR}") 
#This line logs the values of BASE_DIR and FRONTEND_DIR using the logger instance. 
# It provides information about the base directory and the frontend directory for debugging purposes.

app.mount("/assets", StaticFiles(directory=FRONTEND_DIR), name="assets") 
# This line mounts the frontend directory as a static files directory in the FastAPI application. 
# It allows serving static files (like HTML, CSS, JS) from the specified directory. 
# The "/assets" path is used to access these static files in the application.

def _load_joblib_from_s3(bucket: str, key: str, region: str | None = None):
    # Load a joblib object directly from S3 into memory, without writing to disk.
    s3 = boto3.client("s3", region_name=region)
    buffer = BytesIO()
    s3.download_fileobj(bucket, key, buffer)
    buffer.seek(0)
    return joblib.load(buffer)


def load_artifacts():
    model_source = os.getenv("MODEL_SOURCE", "local").lower()

    if model_source == "s3":
        bucket = os.getenv("S3_BUCKET")
        model_key = os.getenv("S3_MODEL_KEY")
        features_key = os.getenv("S3_FEATURES_KEY")
        region = os.getenv("AWS_REGION")

        if not bucket or not model_key or not features_key:
            raise RuntimeError(
                "S3 settings missing. Set S3_BUCKET, S3_MODEL_KEY, and S3_FEATURES_KEY."
            )

        logger.info("Loading model artifacts from S3 bucket=%s", bucket)
        loaded_model = _load_joblib_from_s3(bucket, model_key, region)
        loaded_features = _load_joblib_from_s3(bucket, features_key, region)
        return loaded_model, loaded_features

    model_path = os.getenv("MODEL_LOCAL_PATH", "house_model.joblib")
    features_path = os.getenv("FEATURES_LOCAL_PATH", "house_features.joblib")
    logger.info("Loading model artifacts from local files")
    loaded_model = joblib.load(model_path)
    loaded_features = joblib.load(features_path)
    return loaded_model, loaded_features


model, features = load_artifacts()

#input data model for house price prediction. This model will be used to validate the input data when making predictions.
class HouseFeatures(BaseModel):
    MedInc: float = Field(gt=0, description="Median income in block group")
    HouseAge: float = Field(gt=0, description="Median house age in block group")
    AveRooms: float = Field(gt=0, description="Average number of rooms per household")
    AveBedrms: float = Field(gt=0, description="Average number of bedrooms per household")
    Population: float = Field(gt=0, description="Block group population")
    AveOccup: float = Field(gt=0, description="Average number of household members")
    Latitude: float = Field(..., description="Block group latitude")
    Longitude: float = Field(..., description="Block group longitude")


#home
@app.get("/")
def home():
    return {
        "message": "Welcome to the House Price Prediction API.",
        "status": "API is running successfully.",
        "endpoints": {
            "predict": "send POST request to /predict",
            "health": "send GET request to /health"
        }
    }


@app.get("/ui")
def ui():
    return FileResponse(FRONTEND_DIR / "index.html") 
#This line returns the index.html file from the frontend directory as a response to the /ui endpoint.

@app.get("/health")
def health():
    return {
        "status": "running",
        "model": "RandomForestRegressor",
        "features_count": len(features),
        "model_source": os.getenv("MODEL_SOURCE", "local").lower(),
        "avg_error": "$39,000"
    }


#prediction endpoint
@app.post("/predict")
def predict(house: HouseFeatures):
    try:
        # Convert the input data to a DataFrame
        input_data = pd.DataFrame([
        {
        "MedInc": house.MedInc,
        "HouseAge": house.HouseAge,
        "AveRooms": house.AveRooms,
        "AveBedrms": house.AveBedrms,
        "Population": house.Population,
        "AveOccup": house.AveOccup,
        "Latitude": house.Latitude,
        "Longitude": house.Longitude
        }
    ])
        predicted = model.predict(input_data)[0]  # Make prediction using the trained model
        price_usd = predicted * 100000  # Convert the predicted price to USD

        return {
            "predicted_price": f"${price_usd:,.0f}",  # Return the predicted price in USD format
            "predicted_price_short": f"${predicted:,.2f} hundred thousand",  # Return the predicted price in short format
            "confidence_range": f"${price_usd - 39000:,.0f} to ${price_usd + 39000:,.0f}"  # Return the confidence range based on average error
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"An error occurred during prediction: {e}"  # Raise an HTTPException if any error occurs during prediction
                            )

@app.post("/predict_file")
async def predict_file(file: UploadFile = File(...)): # 3 dots (...) means the file parameter is required. If not provided, FastAPI will return a 422 Unprocessable Entity error.
    if not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=400, 
            detail="Invalid file format. Please upload a CSV file."
            )
    contents = await file.read()  # Read the contents of the uploaded file asynchronously
    #Example: b'MedInc,HouseAge,AveRooms,AveBedrms,Population,AveOccup,Latitude,Longitude\n8.3252,41.0,6.984127,1.023810,322.0,2.555556,37.88,-122.23\n8.3014,21.0,6.238137,0.971880,2401.0,2.109842,37.86,-122.22\n7.2574,52.0,8.288136,1.073446,496.0,2.802260,37.85,-122.24\n8.6961,52.0,5.817352,1.073059,558.0,2.547945,37.85,-122.25\n8.7819,52.0,6.281853,1.081081,565.0,2.181467,37.85,-122.25\n'

    df = pd.read_csv(io.StringIO(contents.decode("utf-8")))  # Convert the file contents to a DataFrame

    required_columns = ["MedInc", "HouseAge", "AveRooms", "AveBedrms", "Population", "AveOccup", "Latitude", "Longitude"]

    missing_columns = [col for col in required_columns if col not in df.columns]
    logger.info(f"Received file: {file.filename} with columns: {df.columns.tolist()}. Data preview: {df.head().to_dict(orient='records')}")
    if missing_columns:
        logger.info(f"Missing columns in the uploaded file: {missing_columns}. Columns found: {df.columns.tolist()}")
        raise HTTPException(
            status_code=400, 
            detail=f"Missing required columns: {', '.join(missing_columns)}"
            )
    
    if len(df) == 0:
        logger.info(f"The uploaded CSV file is empty: {file.filename}")
        raise HTTPException(
            status_code=400, 
            detail="The uploaded CSV file is empty."
            )
    
    try: #Handling unexpected errors during prediction and CSV generation. 
         #If any error occurs, it will be caught and an HTTPException will be raised with a 500 status code and the error message.
        predictions = model.predict(df[required_columns])  # Make predictions using the trained model
        df["Predicted_Price"] = predictions * 100000  # Add the predicted prices to the DataFrame
        df["Predicted_Price_USD"] = df["Predicted_Price"].apply(lambda x: f"${x:,.0f}")  # Format the predicted prices in USD format
        df.drop("Predicted_Price", axis=1, inplace=True)  # Drop the intermediate predicted price column, keep only the formatted USD price column

        # Convert the DataFrame to CSV format for download
        output = io.StringIO() #Create an in-memory string buffer to hold the CSV data. Buffer is used to avoid writing to disk and allows for efficient data handling in memory.
        df.to_csv(output, index=False)
        output.seek(0) #Reset the buffer's current position to the beginning of the stream. This is necessary before reading from the buffer to ensure that the data is read from the start.

        return StreamingResponse( # Return a streaming response with the CSV data for download.
            output, 
            media_type="text/csv", 
            headers={"Content-Disposition": "attachment; filename=predictions.csv"}
            ) #This will return a streaming response with the CSV data, allowing the user to download the predictions as a CSV file. The Content-Disposition header is set to indicate that the response should be treated as an attachment with the specified filename.
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"An error occurred during prediction: {e}"
            )