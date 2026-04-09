# IMPORTS
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

import requests
import json
import os
from datetime import datetime
import re
import time

# CONFIG
WEBHOOK_URL = "https://discord.com/api/webhooks/1489732810762883182/JmTMnV5O452qcvq4KoQbZlB8kKWhLTbQn6BjFJA1jMNw6HoF7MOi3Oc_ZpBmBmkhSXNH"
URL = "https://www.grandchase.net/?category=UPDATE&page=1&lang=es"
ARCHIVO = "eventos.json"

# CARGAR DATOS
if os.path.exists(ARCHIVO):
    with open(ARCHIVO, "r") as f:
        data = json.load(f)
else:
    data = {"eventos": []}

eventos_guardados = data["eventos"]

# LOOP
while True:
    print("🔄 Revisando eventos...")

    hoy = datetime.now()

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.get(URL)

    time.sleep(5)

    # TEXTO COMPLETO
    texto = driver.execute_script("return document.body.innerText")

    driver.quit()

    # 🔥 DETECTAR EVENTOS + DESCRIPCIÓN
    patron = r"(Evento[^\n]*?\(\d{1,2}/\d{1,2}/\d{4}\s*al\s*\d{1,2}/\d{1,2}/\d{4}\))"

    coincidencias = list(re.finditer(patron, texto))

    eventos_nuevos = []

    for i, match in enumerate(coincidencias):

        evento = match.group().strip()

        # 🔹 Obtener bloque de texto después del evento
        inicio_desc = match.end()

        if i + 1 < len(coincidencias):
            fin_desc = coincidencias[i + 1].start()
        else:
            fin_desc = len(texto)

        descripcion = texto[inicio_desc:fin_desc].strip()

        # 🔥 LIMPIAR Y RESUMIR
        resumen = descripcion.replace("\n", " ").strip()

        if len(resumen) > 200:
            resumen = resumen[:200] + "..."

        # 🔹 VALIDAR FECHAS
        fechas = re.findall(r"\d{1,2}/\d{1,2}/\d{4}", evento)

        if len(fechas) >= 2:
            fin = datetime.strptime(fechas[1], "%d/%m/%Y")

            if fin >= hoy:
                if evento not in eventos_guardados:
                    eventos_nuevos.append((evento, resumen))
                    print("Detectado:", evento)

    print("🆕 Total eventos nuevos:", len(eventos_nuevos))

    # 🔹 ENVIAR A DISCORD
    if eventos_nuevos:

        mensaje = ""

        for evento, resumen in eventos_nuevos:
            mensaje += f"🔹 {evento}\n"
            mensaje += f"📝 {resumen}\n\n"

        payload = {
            "content": f"🚨 **Eventos activos en GrandChase** 🚨\n\n{mensaje}"
        }

        try:
            response = requests.post(WEBHOOK_URL, json=payload, timeout=10)
            print("✅ Eventos enviados:", response.status_code)
        except Exception as e:
            print("❌ Error:", e)

        # guardar
        for evento, _ in eventos_nuevos:
            eventos_guardados.append(evento)

        with open(ARCHIVO, "w") as f:
            json.dump({"eventos": eventos_guardados}, f, indent=4)
        break
    else:
        print("✅ No hay eventos nuevos")

    print("⏱️ Esperando...\n")



