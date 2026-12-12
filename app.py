from flask import Flask, render_template, request, send_from_directory
from werkzeug.utils import secure_filename
from PIL import Image
import requests
import os
import uuid

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"

app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Colab AI API
API_URL = "https://drab-caption-during.ngrok-free.dev/predict"

ALLOWED_FORMATS = {"JPEG", "PNG", "TIFF"}


@app.route("/", methods=["GET", "POST"])
def home():

    image_url = None
    image_details = None
    ai_image_url = None
    error = None

    if request.method == "POST":

        image_file = request.files.get("image")

        data_files = {
            "cloudy": request.files.get("cloudy"),
            "radar": request.files.get("radar"),
            "terrain": request.files.get("terrain"),
            "cloud_opacity": request.files.get("cloud_opacity")
        }

        if not image_file or not image_file.filename:
            error = "Please select a satellite preview image."

        elif any(not f or not f.filename for f in data_files.values()):
            error = "Please upload all four required NPY data files."

        else:

            try:
                # Validate preview image
                img = Image.open(image_file.stream)

                if img.format not in ALLOWED_FORMATS:
                    raise ValueError("Unsupported image format")

                img.verify()

                image_file.stream.seek(0)
                img = Image.open(image_file.stream)

                width, height = img.size
                image_format = img.format

                original_name = secure_filename(image_file.filename)

                extension = {
                    "JPEG": ".jpg",
                    "PNG": ".png",
                    "TIFF": ".tiff"
                }[image_format]

                filename = str(uuid.uuid4()) + extension

                save_path = os.path.join(UPLOAD_FOLDER, filename)
                img.save(save_path)

                image_url = f"/uploads/{filename}"

                image_details = {
                    "name": original_name,
                    "width": width,
                    "height": height,
                    "format": image_format,
                    "size": round(os.path.getsize(save_path) / 1024, 2)
                }

                # Send four NPY files to AI API
                api_files = {}

                for key, file in data_files.items():
                    api_files[key] = (
                        secure_filename(file.filename),
                        file.stream,
                        "application/octet-stream"
                    )

                response = requests.post(
                    API_URL,
                    files=api_files,
                    headers={"ngrok-skip-browser-warning": "true"},
                    timeout=300
                )

                if response.status_code == 200:

                    output_filename = f"{uuid.uuid4()}_AI_Output.png"

                    output_path = os.path.join(
                        OUTPUT_FOLDER,
                        output_filename
                    )

                    with open(output_path, "wb") as f:
                        f.write(response.content)

                    ai_image_url = f"/outputs/{output_filename}"

                else:
                    error = (
                        "AI processing failed. API response: "
                        + str(response.status_code)
                        + " - "
                        + response.text[:300]
                    )

            except requests.exceptions.RequestException as e:
                error = f"Could not connect to AI server: {e}"

            except Exception as e:
                error = f"Processing error: {e}"

    return render_template(
        "index.html",
        image_url=image_url,
        image_details=image_details,
        ai_image_url=ai_image_url,
        error=error
    )


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route("/outputs/<filename>")
def output_file(filename):
    return send_from_directory(OUTPUT_FOLDER, filename)


@app.errorhandler(413)
def file_too_large(error):
    return "Files are too large! Maximum combined size is 50 MB.", 413


if __name__ == "__main__":
    app.run(debug=True)