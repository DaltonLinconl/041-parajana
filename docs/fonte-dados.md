# Fonte de dados

Esta página descreve **de onde vêm os dados** do projeto: a origem, como ela está
organizada, qual é o grão de cada registro e como a carga é reproduzida.

## Origem

O **Citi Bike System Data**, publicado pela Lyft (operadora do Citi Bike) num bucket público
da Amazon S3. Cada viagem do sistema vira uma linha; a publicação é mensal, em CSV
compactado, sob o *Citi Bike Data License Agreement* (uso livre com citação da fonte). Não há
credencial nem dado pessoal.

```
https://s3.amazonaws.com/tripdata/2023-citibike-tripdata.zip
```

O endereço e as conferências da carga ficam em `src/config.py` (`URL_ORIGEM`,
`PARTES_ESPERADAS`).

### Extração vigente

Viagens de **maio de 2023**, baixadas no início da análise exploratória (25/11/2026) e conferidas de novo em 07/12/2026. Os meses de
2023 deixaram de ser publicados em arquivos mensais avulsos (o endereço
`202305-citibike-tripdata.zip` responde 404) e passaram para um **zip anual** (~1,6 GB) que
contém um zip por mês. O conteúdo de maio tem as 13 colunas do formato adotado pelo Citi Bike
em 2021:

| Coluna | Conteúdo |
|:---|:---|
| `ride_id` | código único da viagem |
| `rideable_type` | `classic_bike` ou `electric_bike` |
| `started_at`, `ended_at` | data e hora de retirada e de devolução |
| `start_station_name`, `start_station_id` | estação de retirada (o código é texto, ex.: `6364.10`) |
| `end_station_name`, `end_station_id` | estação de devolução |
| `start_lat`, `start_lng`, `end_lat`, `end_lng` | coordenadas de origem e de destino, em graus |
| `member_casual` | `member` (assinante) ou `casual` (avulso) |

## Organização da origem

```
2023-citibike-tripdata.zip
└── 2023-citibike-tripdata/
    ├── 202301-citibike-tripdata.zip
    ├── ...
    ├── 202305-citibike-tripdata.zip
    │   ├── 202305-citibike-tripdata_1.csv
    │   ├── 202305-citibike-tripdata_2.csv
    │   ├── 202305-citibike-tripdata_3.csv
    │   └── 202305-citibike-tripdata_4.csv
    └── ...
```

| Característica | Valor |
|:---|---:|
| Partições (meses) | 12 em 2023; usado 1 (maio) |
| Arquivos de maio | 4 |
| Registros | 3.453.144 |
| Colunas | 13 |
| Volume na origem | ~0,68 GB (CSV de maio) |
| Período | 01/05/2023 a 31/05/2023 |

!!! warning "As partes não são intervalos de tempo"
    Cada parte tem até 1 milhão de viagens, mas o corte é feito **agrupando pela estação de
    destino**, e não pela data: a parte 1 vai de março a 14 de maio, a parte 2 de 30 de abril
    a 31 de maio. Uma parte sozinha tem estações sem nenhum destino. O projeto sempre lê as
    quatro (ver [Entendimento dos dados](entendimento-dados.md)).

## Grão e conteúdo

Cada linha é uma **viagem** (`ride_id`).

A tabela é achatada (desnormalizada): traz embutidas a dimensão **estação** (nome, código e
coordenadas, duas vezes: origem e destino), a dimensão **tempo** (início e fim), o **tipo de
bicicleta** e o **tipo de usuário**. Não há tabela de estações à parte: a posição de cada
estação é derivada das viagens (mediana das coordenadas).

As métricas aditivas são:

| Métrica | Descrição |
|:---|:---|
| `viagens` (contagem de linhas) | número de viagens; somada por estação de origem dá as **origens**, por estação de destino dá os **destinos** |
| `duracao_min` (derivada) | minutos entre retirada e devolução; aditiva só para tempo total de uso — para comparar, usa-se a mediana |

## Fluxo de dados no projeto

```mermaid
flowchart LR
    A["Origem S3<br/>zip anual, 4 CSV de maio, 675 MB"] --> B["data/raw<br/>4 CSV + manifesto_carga.json"]
    B --> C["data/processed/viagens_tratadas.parquet<br/>3.445.037 viagens, 11 colunas"]
    C --> D["data/processed/estacoes.csv<br/>1.823 estações"]
    D --> E["notebooks 04 a 06<br/>regiões, avaliação, classificador"]
```

A carga é feita por `src/data/ingestao.py` (`uv run invoke ingestao`) e é **idempotente**: se
as quatro partes já estão em `data/raw`, ela só confere SHA-256 e número de linhas de cada uma
e regrava o manifesto; se falta alguma, baixa o zip anual, extrai só as partes de maio e
confere antes de gravar. Um arquivo que não confere nunca substitui o anterior — a ingestão
termina com erro.

## Fontes complementares

Nenhuma. A capacidade das estações (feed GBFS) e as viagens de Jersey City (arquivo `JC-…`)
ficaram como pendência de dados em [Critérios de sucesso](criterios-sucesso.md).

## Reprodução

```bash
uv run invoke ingestao                     # confere (ou baixa) data/raw e grava o manifesto
uv run invoke notebooks                    # 00 a 06, em ordem
uv run invoke notebooks --de 03-preparacao # recomeça a partir de um notebook
```
