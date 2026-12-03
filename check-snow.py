import os
import json
import subprocess
from datetime import datetime
from google import genai
from PIL import Image

WEBCAM_URL = os.environ["https://www.skylinewebcams.com/it/webcam/italia/abruzzo/laquila/pescocostanzo.html"]

# 1. Estrae l'URL del flusso video diretto tramite yt-dlp e salva un fotogramma con ffmpeg
stream_url = subprocess.check_output(["yt-dlp", "-g", "-f", "best", WEBCAM_URL]).decode("utf-8").strip().split("\n")[0]
subprocess.run(["ffmpeg", "-y", "-i", stream_url, "-frames:v", "1", "frame.jpg"], check=True)

# 2. Analizza il fotogramma con Gemini
img = Image.open("frame.jpg")
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

prompt = """
Guarda questo fotogramma di una webcam meteo. 
Rispondi SOLO con un oggetto JSON valido con questo formato esatto, senza markdown:
{"snow": true/false, "details": "breve descrizione in italiano di max 10 parole"}
Imposta "snow" su true SOLO se vedi fiocchi che cadono o neve fresca che si sta accumulando ora.
"""

ai_response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=[img, prompt]
)

# 3. Pulisce eventuali tag markdown e aggiorna data/status.json
clean_text = ai_response.text.strip().removeprefix("```json").removesuffix("```").strip()
result = json.loads(clean_text)
result["last_check"] = datetime.now().strftime("%d/%m/%Y %H:%M")

with open("data/status.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

