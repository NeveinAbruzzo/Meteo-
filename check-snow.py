import os
import json
from datetime import datetime
from playwright.sync_api import sync_playwright
from google import genai
from PIL import Image

# 1. Apre la pagina reale con un browser invisibile e scatta lo screenshot
PAGE_URL = "https://www.skylinewebcams.com/en/webcam/iceland/greater-reykjavik/reykjavik/hallgrimskirkja-church.html"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    page.goto(PAGE_URL, timeout=30000)
    page.wait_for_timeout(3000)

    # 1. Chiude l'eventuale banner dei cookie (se presente)
    try:
        page.locator("button:has-text('Accetta'), button:has-text('Accept'), .fc-cta-consent").first.click(timeout=2000)
    except:
        pass

    # 2. Simula un clic al centro del player video per avviare lo streaming
    try:
        page.locator("#webcam, .webcam-container, video").first.click(timeout=3000)
    except:
        # Se non trova il contenitore specifico, clicca al centro dello schermo
        page.mouse.click(640, 400)

    # 3. Aspetta 6 secondi che lo streaming parta davvero prima dello screenshot
    page.wait_for_timeout(6000)
    page.screenshot(path="webcam.png")
    browser.close()


img = Image.open("webcam.png")

# 2. Chiede all'AI se sta nevicando
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
prompt = """
Guarda il riquadro del video live in questa schermata di una webcam a Pescocostanzo. 
Rispondi SOLO con un oggetto JSON valido con questo formato esatto, senza markdown:
{"snow": true/false, "details": "breve descrizione in italiano di max 10 parole"}
Imposta "snow" su true SOLO se vedi fiocchi che cadono o neve fresca che si sta accumulando ora.
"""

ai_response = client.models.generate_content(
    model="gemini-3.5-flash-lite"
,
    contents=[img, prompt]
)

# 3. Salva il risultato in status.js
clean_text = ai_response.text.strip().removeprefix("```json").removesuffix("```").strip()
result = json.loads(clean_text)
result["last_check"] = datetime.now().strftime("%d/%m/%Y %H:%M")

with open("status.js", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
