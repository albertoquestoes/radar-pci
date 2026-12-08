
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time

URL = "https://www.pciconcursos.com.br/noticias/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; RadarPCI/1.0)"
}

# Páginas de navegação que não são notícias
CATEGORIAS = {
    "nacional", "sudeste", "sul", "centro-oeste",
    "nordeste", "norte",
    "ac", "al", "ap", "am", "ba", "ce", "df",
    "es", "go", "ma", "mt", "ms", "mg", "pa",
    "pb", "pr", "pe", "pi", "rj", "rn", "rs",
    "ro", "rr", "sc", "sp", "se", "to"
}

sessao = requests.Session()
sessao.headers.update(HEADERS)

try:
    resposta = sessao.get(URL, timeout=30)
    print("STATUS DA LISTAGEM:", resposta.status_code)
    resposta.raise_for_status()

    soup = BeautifulSoup(resposta.text, "html.parser")
    noticias = {}

    for link in soup.find_all("a", href=True):
        titulo = link.get_text(" ", strip=True)
        endereco = urljoin(URL, link["href"])
        parsed = urlparse(endereco)

        partes = [
            parte for parte in parsed.path.strip("/").split("/")
            if parte
        ]

        if (
            parsed.netloc in ["www.pciconcursos.com.br", "pciconcursos.com.br"]
            and len(partes) == 2
            and partes[0] == "noticias"
            and partes[1].lower() not in CATEGORIAS
            and titulo
        ):
            noticias[endereco] = titulo

    print("\nNOTÍCIAS CANDIDATAS:", len(noticias))

    for endereco, titulo_lista in noticias.items():
        try:
            artigo = sessao.get(endereco, timeout=20)
            artigo.raise_for_status()

            pagina = BeautifulSoup(artigo.text, "html.parser")

            titulo = pagina.title.get_text(" ", strip=True) if pagina.title else titulo_lista

            descricao = ""

            meta = pagina.find("meta", attrs={"name": "description"})
            if meta:
                descricao = meta.get("content", "").strip()

            if not descricao:
                meta = pagina.find("meta", attrs={"property": "og:description"})
                if meta:
                    descricao = meta.get("content", "").strip()

            print("\nTÍTULO:", titulo)
            print("META-DESCRIPTION:", descricao or "NÃO ENCONTRADA")
            print("LINK:", endereco)
            print("---")

        except Exception as erro_artigo:
            print("\nERRO NO ARTIGO:", endereco, erro_artigo)

        time.sleep(0.5)

except Exception as erro:
    print("ERRO NA COLETA:", erro)
