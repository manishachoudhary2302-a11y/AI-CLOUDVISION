import requests
import os

API_URL = "https://drab-caption-during.ngrok-free.dev/predict"

DATA_FOLDER = "sample_data"

files = {
    "cloudy": open(os.path.join(DATA_FOLDER, "cloudy.npy"), "rb"),
    "radar": open(os.path.join(DATA_FOLDER, "radar.npy"), "rb"),
    "terrain": open(os.path.join(DATA_FOLDER, "terrain.npy"), "rb"),
    "cloud_opacity": open(os.path.join(DATA_FOLDER, "cloud_opacity.npy"), "rb")
}

try:
    print("Sending satellite data to AI CLOUDVISION...")

    response = requests.post(
        API_URL,
        files=files,
        headers={"ngrok-skip-browser-warning": "true"},
        timeout=180
    )

    if response.status_code == 200:
        output_path = os.path.join(
            "outputs",
            "API_Test_Output.png"
        )

        with open(output_path, "wb") as f:
            f.write(response.content)

        print("SUCCESS! AI prediction completed.")
        print("Output saved:", output_path)

    else:
        print("API Error:", response.status_code)
        print(response.text)

except Exception as e:
    print("Connection Error:", e)

finally:
    for file in files.values():
        file.close()