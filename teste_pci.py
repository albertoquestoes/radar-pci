
import requests
from bs4 import BeautifulSoup

URL = "https://www.pciconcursos.com.br/noticias/"

headers = {
    "User-Agent": "Mozilla/5.0 (compatible; RadarPCI/1.0)"
}

try:
    resposta = requests.get(
        URL,
        headers=headers,
        timeout=30
    )

    print("Status HTTP:", resposta.status_code)
    print("Tamanho da resposta:", len(resposta.text))

    resposta.raise_for_status()

    soup = BeautifulSoup(resposta.text, "html.parser")

    titulos = soup.find_all("a", href=True)

    encontrados = 0

    for link in titulos:
        texto = link.get_text(" ", strip=True)
        endereco = link["href"]

        if texto and "pciconcursos.com.br" in endereco:
            print("TÍTULO:", texto)
            print("LINK:", endereco)
            print("---")
            encontrados += 1

    print("Total de links identificados:", encontrados)

except Exception as erro:
    print("ERRO NA COLETA:", erro)
