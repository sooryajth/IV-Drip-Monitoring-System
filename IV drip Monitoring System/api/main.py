from fastapi import FastAPI, UploadFile, File
import shutil

from src.counter import count_drops


app = FastAPI()


@app.get("/")
def home():

    return {
        "message": "IV Drip Monitoring API is running"
    }


@app.post("/analyze")
def analyze_video(
    file: UploadFile = File(...)
):

    video_path = "uploaded_video.mp4"

    # Save uploaded video
    with open(video_path, "wb") as buffer:

        shutil.copyfileobj(
            file.file,
            buffer
        )

    # Analyze video
    result = count_drops(video_path)

    # Return results
    return {

        "filename": file.filename,

        "drop_count": result["drop_count"],

        "drip_rate": result["drip_rate"],

        "flow_status": result["flow_status"],

        "anomaly": result["anomaly"],

        "anomaly_status": result["anomaly_status"],

        "rate_history": result["rate_history"]
    }