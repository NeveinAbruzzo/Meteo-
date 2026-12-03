import os
import json
import requests
from datetime import datetime
from google import genai
from PIL import Image
from io import BytesIO

# 1. Scarica l'immagine aggiornata da SkylineWebcams
WEBCAM_URL = os.environ["https://www.skylinewebcams.com/it/webcam/italia/abruzzo/laquila/pescocostanzo.html"]
headers = {"User-Agent": "Mozilla/5.0"}
response = requests.get(WEBCAM_URL, headers=headers, timeout=15)
response.raise_for_status()

img = Image.open(BytesIO(response.content))

# 2. Chiede all'AI se sta nevicando
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
prompt = """
Guarda questa immagine di una webcam meteo a Pescocostanzo. 
Rispondi SOLO con un oggetto JSON valido con questo formato esatto, senza markdown:
{"snow": true/false, "details": "breve descrizione in italiano di max 10 parole"}
Imposta "snow" su true SOLO se vedi fiocchi che cadono o neve fresca che si sta accumulando ora.
"""

ai_response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=[img, prompt]
)

# 3. Salva il risultato in data/status.json
clean_text = ai_response.text.strip().removeprefix("```json").removesuffix("```").strip()
result = json.loads(clean_text)
result["last_check"] = datetime.now().strftime("%d/%m/%Y %H:%M")

with open("data/status.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
