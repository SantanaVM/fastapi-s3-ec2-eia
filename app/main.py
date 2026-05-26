from fastapi import FastAPI, UploadFile, File, HTTPException
import boto3
from botocore.exceptions import ClientError
from datetime import datetime
import os

app = FastAPI()

BUCKET_NAME = "imagenes-fastapi-eia"

s3 = boto3.client("s3")

@app.post("/upload/")
async def upload_image(username: str, file: UploadFile = File(...)):

    if file.content_type not in ["image/png", "image/jpeg"]:
        raise HTTPException(
            status_code=415,
            detail="Solo se permiten PNG y JPG/JPEG"
        )

    key = f"{username}/{file.filename}"

    s3.upload_fileobj(
        file.file,
        BUCKET_NAME,
        key
    )

    return {
        "message": "Imagen subida correctamente",
        "file": key
    }


@app.get("/image/")
def get_image(username: str, filename: str):

    key = f"{username}/{filename}"

    try:
        metadata = s3.head_object(
            Bucket=BUCKET_NAME,
            Key=key
        )

    except ClientError:
        raise HTTPException(
            status_code=404,
            detail="Usuario o imagen no encontrada"
        )

    url = s3.generate_presigned_url(
        "get_object",
        Params={
            "Bucket": BUCKET_NAME,
            "Key": key
        },
        ExpiresIn=3600
    )

    return {
        "url": url,
        "upload_date": metadata["LastModified"]
    }
