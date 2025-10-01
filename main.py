import os
from fastapi import FastAPI, HTTPException
import boto3
from botocore.exceptions import NoCredentialsError, ClientError

app = FastAPI()

BUCKET_NAME = os.getenv("BUCKET_NAME")
FILE_KEY = os.getenv("FILE_KEY")  # Nome do arquivo .txt no bucket

s3_client = boto3.client("s3")


@app.get("/health")
def health_check():
    return {"status": "up"}


@app.get("/get-info")
def get_info_from_s3():
    if not BUCKET_NAME or not FILE_KEY:
        raise HTTPException(
            status_code=500,
            detail="As variáveis de ambiente BUCKET_NAME e FILE_KEY não foram configuradas.",
        )

    try:
        response = s3_client.get_object(Bucket=BUCKET_NAME, Key=FILE_KEY)

        file_content = response["Body"].read().decode("utf-8")

        return {"email": file_content.strip()}

    except NoCredentialsError:
        raise HTTPException(
            status_code=500, detail="Credenciais da AWS não encontradas."
        )
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchBucket":
            raise HTTPException(
                status_code=404, detail=f"O bucket '{BUCKET_NAME}' não existe."
            )
        elif e.response["Error"]["Code"] == "NoSuchKey":
            raise HTTPException(
                status_code=404,
                detail=f"O arquivo '{FILE_KEY}' não foi encontrado no bucket.",
            )
        else:
            raise HTTPException(status_code=500, detail=f"Erro ao acessar o S3: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Um erro inesperado ocorreu: {e}")
