
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

URL = "https://www.pciconcursos.com.br/noticias/"

headers = {
    "User-Agent": "Mozilla/5.0 (compatible; RadarPCI/1.0)"
}

try:
    resposta = requests.get(URL, headers=headers, timeout=30)
    print("Status HTTP:", resposta.status_code)
    resposta.raise_for_status()

    soup = BeautifulSoup(resposta.text, "html.parser")

    noticias = {}

    for link in soup.find_all("a", href=True):
        titulo = link.get_text(" ", strip=True)
        endereco = urljoin(URL, link["href"])
        parsed = urlparse(endereco)

        if (
            parsed.netloc in ["www.pciconcursos.com.br", "pciconcursos.com.br"]
            and parsed.path.startswith("/noticias/")
            and parsed.path != "/noticias/"
            and titulo
        ):
            noticias[endereco] = titulo

    print("\nTOTAL DE NOTÍCIAS IDENTIFICADAS:", len(noticias))

    for endereco, titulo in noticias.items():
        print("\nTÍTULO:", titulo)
        print("LINK:", endereco)
        print("---")

except Exception as erro:
    print("ERRO NA COLETA:", erro)
