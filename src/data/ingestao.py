"""Ingestão: materializa as partes do mês em data/raw e grava o manifesto da carga.

Uso: `uv run invoke ingestao` (ou `uv run python -m src.data.ingestao`).

- Se as quatro partes já estão em `data/raw`, só confere SHA-256 e número de linhas.
- Se falta alguma, baixa o zip anual público do Citi Bike, extrai as partes de maio e confere.
- A camada bruta é imutável: um arquivo que não confere nunca substitui o anterior, e a
  ingestão termina com erro em vez de seguir com dado diferente do analisado.
- É idempotente: rodar de novo não duplica nem altera nada.
"""

from __future__ import annotations

import hashlib
import io
import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen

from src.config import DATA_RAW, MANIFESTO, PARTES_ESPERADAS, URL_ORIGEM, ZIP_DO_MES


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def contar_linhas(caminho: Path) -> int:
    with open(caminho, "rb") as f:
        return sum(1 for _ in f) - 1  # menos o cabeçalho


def baixar_partes(faltando: list[str]) -> None:
    """Baixa o zip anual para um arquivo temporário, abre o zip de maio e extrai as partes."""
    zip_anual = DATA_RAW / "_download_2023.zip"
    print(f"Baixando {URL_ORIGEM} (~1,6 GB) ...")
    with urlopen(URL_ORIGEM) as resposta, open(zip_anual, "wb") as f:
        shutil.copyfileobj(resposta, f, length=1 << 20)
    try:
        with zipfile.ZipFile(zip_anual) as anual:
            with zipfile.ZipFile(io.BytesIO(anual.read(ZIP_DO_MES))) as mes:
                for membro in mes.namelist():
                    nome = Path(membro).name
                    if nome not in faltando:
                        continue
                    destino = DATA_RAW / nome
                    temporario = destino.with_suffix(".tmp")
                    temporario.write_bytes(mes.read(membro))
                    esperado, _ = PARTES_ESPERADAS[nome]
                    if sha256(temporario) != esperado:
                        temporario.unlink()
                        raise ValueError(f"{nome}: o arquivo publicado mudou (SHA-256 diferente)")
                    temporario.replace(destino)
    finally:
        zip_anual.unlink(missing_ok=True)


def main() -> None:
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    faltando = [n for n in PARTES_ESPERADAS if not (DATA_RAW / n).exists()]
    if faltando:
        baixar_partes(faltando)

    partes = []
    for nome, (hash_esperado, linhas_esperadas) in PARTES_ESPERADAS.items():
        caminho = DATA_RAW / nome
        h, n = sha256(caminho), contar_linhas(caminho)
        if h != hash_esperado or n != linhas_esperadas:
            raise ValueError(
                f"{nome}: esperado {linhas_esperadas} linhas e hash {hash_esperado[:12]}…,"
                f" encontrado {n} linhas e hash {h[:12]}…"
            )
        partes.append({"arquivo": nome, "sha256": h, "linhas": n, "bytes": caminho.stat().st_size})
        print(f"ok  {nome}  {n:>9,} viagens")

    manifesto = {
        "origem": URL_ORIGEM,
        "conferido_em": datetime.now().isoformat(timespec="seconds"),
        "total_viagens": sum(p["linhas"] for p in partes),
        "partes": partes,
    }
    MANIFESTO.write_text(json.dumps(manifesto, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Manifesto gravado em {MANIFESTO}")


if __name__ == "__main__":
    main()
