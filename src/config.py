"""Configuração central do projeto.

Concentra caminhos, semente, limites geográficos e as metas do Canvas do Problema,
para que notebooks, testes e a aplicação Streamlit usem exatamente os mesmos valores.
Nenhum outro módulo deve montar caminho na mão.
"""

from __future__ import annotations

from pathlib import Path

# --------------------------------------------------------------------------- #
# Caminhos
# --------------------------------------------------------------------------- #

RAIZ = Path(__file__).resolve().parents[1]

DATA = RAIZ / "data"
DATA_RAW = DATA / "raw"
DATA_PROCESSED = DATA / "processed"
DATA_EXTERNAL = DATA / "external"

MODELS = RAIZ / "models"
REPORTS = RAIZ / "reports"
TABLES = REPORTS / "tables"
REFERENCES = RAIZ / "references"
DOCS = RAIZ / "docs"
# Figuras ficam abaixo de docs/ porque o MkDocs só publica o que está lá dentro.
IMAGENS = DOCS / "imagens"

# --------------------------------------------------------------------------- #
# Fonte dos dados
# --------------------------------------------------------------------------- #

#: Citi Bike System Data. O ano de 2023 é publicado num zip anual (~1,6 GB) que contém um zip
#: por mês; o de maio traz 4 partes em CSV.
URL_ORIGEM = "https://s3.amazonaws.com/tripdata/2023-citibike-tripdata.zip"
ZIP_DO_MES = "2023-citibike-tripdata/202305-citibike-tripdata.zip"
ARQUIVOS_BRUTOS = [DATA_RAW / f"202305-citibike-tripdata_{i}.csv" for i in range(1, 5)]
MANIFESTO = DATA_RAW / "manifesto_carga.json"

#: Conferência da carga: SHA-256 e número de viagens de cada parte, apurados em 07/12/2026.
#: Se o Citi Bike republicar o mês, a ingestão acusa a diferença em vez de seguir em silêncio.
PARTES_ESPERADAS = {
    "202305-citibike-tripdata_1.csv": (
        "2238d0e9408f1615d8a4267d98261089611f1b1a05ade217e9070db94c799233",
        1_000_000,
    ),
    "202305-citibike-tripdata_2.csv": (
        "d07ae566557fe2a1f6cfa0db893d633289d4ff177a0ebc6660f13189bc1b7bbc",
        1_000_000,
    ),
    "202305-citibike-tripdata_3.csv": (
        "407770514817b1c3af62ef6d6df8a3b201e92a90eceac54f5ed5f152d4b792c9",
        1_000_000,
    ),
    "202305-citibike-tripdata_4.csv": (
        "3696c686373880ab67ff741673caf1ea38aa401ddd489845a92de17f27eb849c",
        453_144,
    ),
}

#: Colunas de identificador de estação vêm como "6364.10": lidas como número perdem o zero
#: final e deixam de casar com a mesma estação escrita como texto.
DTYPES_BRUTO = {"start_station_id": str, "end_station_id": str}
COLS_DATA = ["started_at", "ended_at"]

VIAGENS_TRATADAS = DATA_PROCESSED / "viagens_tratadas.parquet"
ESTACOES = DATA_PROCESSED / "estacoes.csv"
ESTACOES_PREPARADAS = DATA_PROCESSED / "estacoes_preparadas.csv"
ESTACOES_REGIOES = DATA_PROCESSED / "estacoes_regioes.csv"

MODELO_AGRUPAMENTO = MODELS / "agrupamento.joblib"
MODELO_CLASSIFICADOR = MODELS / "classificador_regiao.joblib"
MODELO_SELECIONADO = MODELS / "selecionado.json"
LINHA_DE_BASE = MODELS / "linha_de_base.json"

# --------------------------------------------------------------------------- #
# Reprodutibilidade e formato das tabelas
# --------------------------------------------------------------------------- #

SEMENTE = 42
#: Separador e decimal das tabelas exportadas (abrem direto no Excel em pt-BR).
CSV_SEP = ";"
CSV_DECIMAL = ","

# --------------------------------------------------------------------------- #
# Regras de negócio e de limpeza (Canvas do Problema e notebook 01)
# --------------------------------------------------------------------------- #

#: Área de operação do Citi Bike (Nova York e Jersey City).
LAT_MIN, LAT_MAX = 40.4, 41.0
LNG_MIN, LNG_MAX = -74.3, -73.6

#: Origem da projeção em km: Empire State Building.
LAT_REF, LNG_REF = 40.7484, -73.9857

#: Menos de 1 minuto é desistência; mais de 24 horas é bicicleta não devolvida.
DURACAO_MIN_MIN = 1.0
DURACAO_MAX_MIN = 24 * 60

#: Estações de oficina e depósito: não são pontos de uso do público. Lista explícita, e não
#: padrão de texto, porque "Morgan" também é nome de avenida no Brooklyn (Morgan Ave & ...).
ESTACOES_OPERACIONAIS = (
    "190 Morgan",
    "Morgan Bike Mechanics",
    "Morgan Loading Docks",
    "Morgan Warehouse Monolith",
    "Shop Morgan",
)

#: Uma estação precisa de ao menos 1 movimento (origem ou destino) por dia do período.
MOVIMENTO_MIN_POR_DIA = 1.0

# --------------------------------------------------------------------------- #
# Metas do Canvas do Problema (seções 4 e 6)
# --------------------------------------------------------------------------- #

K_MIN, K_MAX = 4, 12  # uma rota de rebalanceamento por região
MENOR_REGIAO_MIN = 0.03  # a menor região tem ao menos 3% das estações
MAIOR_REGIAO_MAX = 0.50  # nenhuma região com mais da metade das estações
RAZAO_MOVIMENTO_MIN = 1.3  # maior / menor mediana de movimento por estação
ALFA = 0.05
ACURACIA_MIN = 0.85  # estação nova classificada na região certa
SILHUETA_MIN = 0.25
COBERTURA_MIN = 0.95
CONCENTRACAO_ESTACOES_MAX = 0.30  # regiões prioritárias somam no máximo 30% das estações
CONCENTRACAO_MOVIMENTO_MIN = 0.40  # ... e ao menos 40% do movimento
SALDO_RELEVANTE = 0.02  # saldo acima de 2% do movimento da região
