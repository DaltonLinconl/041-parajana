"""Tarefas do projeto executadas com o invoke.

Liste as tarefas disponíveis com `uv run invoke --list`.
"""

from pathlib import Path

from invoke import task

#: Ordem oficial do pipeline: cada notebook lê o que o anterior gravou.
NOTEBOOKS = [
    "00-dicionario-dados",
    "01-analise-exploratoria",
    "02-ajustes-dados",
    "03-preparacao",
    "04-0-modelagem-cluster",
    "04-1-modelagem-cotovelo",
    "05-avaliacao",
    "06-implantacao",
]


@task
def ingestao(c):
    """Confere (ou baixa) as 4 partes de maio/2023 em data/raw e grava o manifesto."""
    c.run("python -m src.data.ingestao")


@task(help={"de": "primeiro notebook a executar (ex.: 03-preparacao)"})
def notebooks(c, de=None):
    """Executa os notebooks na ordem, gravando as saídas no próprio notebook."""
    inicio = NOTEBOOKS.index(de) if de else 0
    for nome in NOTEBOOKS[inicio:]:
        caminho = Path("notebooks") / f"{nome}.ipynb"
        print(f"-> {caminho}")
        c.run(
            "jupyter nbconvert --to notebook --execute --inplace "
            f"--ExecutePreprocessor.timeout=3600 {caminho}"
        )


@task
def lab(c):
    """Abre o JupyterLab."""
    c.run("jupyter lab")


@task
def app(c):
    """Executa a aplicação Streamlit definida em src/deployment/app.py."""
    c.run("streamlit run src/deployment/app.py")


@task
def docs(c):
    """Serve a documentação localmente em http://127.0.0.1:8000."""
    c.run("mkdocs serve")


@task
def build(c):
    """Gera o site estático da documentação no diretório site/."""
    c.run("mkdocs build")


@task
def lint(c):
    """Verifica o código com o ruff (lint e formatação)."""
    c.run("ruff check src tasks.py")
    c.run("ruff format --check src tasks.py")


@task
def fmt(c):
    """Formata o código e aplica correções automáticas do ruff."""
    c.run("ruff format src tasks.py")
    c.run("ruff check --fix src tasks.py")


@task
def test(c):
    """Executa a suíte de testes com o pytest."""
    c.run("pytest")
