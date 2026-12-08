
import os
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

PCI_URL = "https://www.pciconcursos.com.br/noticias/"

SUPABASE_URL = os.environ["SUPABASE_URL"].strip().rstrip("/")
SUPABASE_KEY = os.environ["SUPABASE_SECRET_KEY"].strip()

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; RadarPCI/1.0)"
}

DB_HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=ignore-duplicates,return=minimal"
}

CATEGORIAS = {
    "nacional", "sudeste", "sul", "centrooeste",
    "centro-oeste", "nordeste", "norte",
    "ac", "al", "ap", "am", "ba", "ce", "df",
    "es", "go", "ma", "mt", "ms", "mg", "pa",
    "pb", "pr", "pe", "pi", "rj", "rn", "rs",
    "ro", "rr", "sc", "sp", "se", "to"
}

sessao = requests.Session()
sessao.headers.update(HEADERS)


def consultar_banco(tabela, parametros=""):
    url = f"{SUPABASE_URL}/rest/v1/{tabela}?{parametros}"
    resposta = requests.get(
        url,
        headers=DB_HEADERS,
        timeout=30
    )
    resposta.raise_for_status()
    return resposta.json()


def gravar_banco(tabela, dados):
    if not dados:
        return

    url = f"{SUPABASE_URL}/rest/v1/{tabela}"

    resposta = requests.post(
        url,
        headers=DB_HEADERS,
        json=dados,
        timeout=30
    )

    resposta.raise_for_status()


def buscar_noticias():
    resposta = sessao.get(PCI_URL, timeout=30)
    resposta.raise_for_status()

    soup = BeautifulSoup(resposta.text, "html.parser")
    noticias = {}

    for link in soup.find_all("a", href=True):
        titulo = link.get_text(" ", strip=True)
        endereco = urljoin(PCI_URL, link["href"])
        parsed = urlparse(endereco)

        partes = [
            parte for parte in parsed.path.strip("/").split("/")
            if parte
        ]

        if (
            parsed.netloc in [
                "www.pciconcursos.com.br",
                "pciconcursos.com.br"
            ]
            and len(partes) == 2
            and partes[0] == "noticias"
            and partes[1].lower() not in CATEGORIAS
            and titulo
        ):
            noticias[endereco] = titulo

    return noticias


def extrair_artigo(endereco, titulo_lista):
    resposta = sessao.get(endereco, timeout=30)
    resposta.raise_for_status()

    pagina = BeautifulSoup(resposta.text, "html.parser")

    titulo = (
        pagina.title.get_text(" ", strip=True)
        if pagina.title
        else titulo_lista
    )

    descricao = ""

    meta = pagina.find(
        "meta",
        attrs={"name": "description"}
    )

    if meta:
        descricao = meta.get("content", "").strip()

    if not descricao:
        meta = pagina.find(
            "meta",
            attrs={"property": "og:description"}
        )

        if meta:
            descricao = meta.get("content", "").strip()

    return {
        "titulo": titulo,
        "meta_description": descricao,
        "link": endereco
    }


def executar():
    print("Consultando notícias do PCI...")

    noticias = buscar_noticias()

    print("Notícias candidatas:", len(noticias))

    conhecidas = consultar_banco(
        "radar_pci_seen",
        "select=link"
    )

    links_conhecidos = {
        item["link"] for item in conhecidas
    }

    # Primeira execução: cria a referência inicial.
    # Não importa notícias antigas para o Radar.

    if not links_conhecidos:
        print("Primeira execução: criando referência inicial.")

        registros = [
            {"link": link}
            for link in noticias
        ]

        gravar_banco("radar_pci_seen", registros)

        print("Links registrados:", len(registros))
        print("Nenhuma notícia antiga foi importada.")
        return

    novas = {
        link: titulo
        for link, titulo in noticias.items()
        if link not in links_conhecidos
    }

    print("Novas publicações encontradas:", len(novas))

    total_salvas = 0

    for endereco, titulo_lista in novas.items():

        try:
            artigo = extrair_artigo(endereco, titulo_lista)

            # Salva a notícia.
            gravar_banco("radar_pci", [artigo])

            # Marca o link como conhecido somente após salvar.
            gravar_banco(
                "radar_pci_seen",
                [{"link": endereco}]
            )

            total_salvas += 1

            print("NOVA NOTÍCIA:", artigo["titulo"])
            print("DESCRIÇÃO:", artigo["meta_description"])
            print("LINK:", artigo["link"])
            print("---")

        except Exception as erro:
            print("ERRO AO PROCESSAR:", endereco)
            print(str(erro))

        time.sleep(0.5)

    print("Total de notícias gravadas:", total_salvas)


if __name__ == "__main__":
    try:
        executar()
    except Exception as erro:
        print("ERRO GERAL:", str(erro))
        raise
