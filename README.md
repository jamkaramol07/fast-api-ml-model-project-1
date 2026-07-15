# House Prediction API Deployment Guide (Docker + AWS EC2 + S3)

## 1) Why store joblib files in S3?

Large model artifacts should not be committed to GitHub. S3 is a better place to store:
- `house_model.joblib`
- `house_features.joblib`

This project supports loading model artifacts from:
- local files (default)
- S3 (`MODEL_SOURCE=s3`)

## 2) Upload model artifacts to S3

Create a bucket (example name):
- `your-model-bucket-name`

Upload files using AWS CLI:

```powershell
aws s3 cp .\house_model.joblib s3://your-model-bucket-name/models/house_model.joblib
aws s3 cp .\house_features.joblib s3://your-model-bucket-name/models/house_features.joblib
```

## 3) Configure app to load from S3

Use environment variables (see `.env.example`):

```env
MODEL_SOURCE=s3
AWS_REGION=us-east-1
S3_BUCKET=your-model-bucket-name
S3_MODEL_KEY=models/house_model.joblib
S3_FEATURES_KEY=models/house_features.joblib
```

If `MODEL_SOURCE=local`, the app uses:
- `MODEL_LOCAL_PATH`
- `FEATURES_LOCAL_PATH`

## 4) Docker build and run locally

Build:

```powershell
docker build -t house-prediction-api:latest .
```

Run (S3 mode):

```powershell
docker run --rm -p 8000:8000 --env-file .env house-prediction-api:latest
```

Open:
- `http://localhost:8000/`
- `http://localhost:8000/docs`

## 5) Deploy on AWS EC2

1. Launch EC2 instance (Amazon Linux or Ubuntu).
2. Install Docker.
3. Attach an IAM role to EC2 with S3 read access to your model bucket.
4. Copy project to EC2 (git clone or scp).
5. Build image:

```bash
docker build -t house-prediction-api:latest .
```

6. Create `.env` on EC2 using values from `.env.example`.
7. Run container:

```bash
docker run -d --name house-api -p 80:8000 --env-file .env --restart unless-stopped house-prediction-api:latest
```

8. Open EC2 security group inbound rules:
- allow port `80` from your source CIDR.

## 6) Minimum IAM policy for S3 read

Attach this to the EC2 role (replace bucket name):

```json
{
	"Version": "2012-10-17",
	"Statement": [
		{
			"Effect": "Allow",
			"Action": [
				"s3:GetObject"
			],
			"Resource": [
				"arn:aws:s3:::your-model-bucket-name/models/*"
			]
		},
		{
			"Effect": "Allow",
			"Action": [
				"s3:ListBucket"
			],
			"Resource": "arn:aws:s3:::your-model-bucket-name"
		}
	]
}
```

## 7) Should Dockerfile be created before or after S3 integration?

Best practice:
1. Add S3 integration first in application code.
2. Then build Docker image.

Reason: your container should already know how to load artifacts in the target environment. This avoids rebuilding logic later.

In this repo, both are now in place, so you can deploy directly.
