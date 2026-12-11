# Regiões de maior movimentação do Citi Bike

O Citi Bike, sistema de bicicletas compartilhadas de Nova York, rebalanceia a frota com
caminhões e equipes. Estações vazias ou cheias são a principal reclamação dos usuários, e o
rebalanceamento é o maior custo operacional — mas a frota não é distribuída por uma divisão
da rede baseada no uso. Este projeto aplica o **CRISP-DM** às **3,45 milhões de viagens de
maio de 2023** para dividir as **1.823 estações** em regiões geográficas e mostrar onde o
movimento se concentra.

**Resultado:** 5 regiões; a **região A** (Midtown, Downtown e Williamsburg) tem **22,5% das
estações e 51,9% do movimento**. Os 9 critérios de sucesso definidos antes da modelagem foram
atendidos. Relatório completo em [`docs/relatorio-final.md`](docs/relatorio-final.md).

![Mapa das regiões](docs/imagens/modelagem/mapa-regioes.png)

## Objetivos e resultados chave

- **O1 — Dividir as estações em regiões de rebalanceamento**
    - KR1: de 4 a 12 regiões, a menor com ao menos 3% das estações → **5 regiões, menor com 17,4%**
    - KR2: o movimento por estação difere entre as regiões (razão ≥ 1,3, p < 0,05) → **razão 7,57, p ≈ 1e-172**
    - KR3: regiões prioritárias com ≤ 30% das estações concentram ≥ 40% do movimento → **22,5% → 51,9%**
- **O2 — Medir o saldo (origens − destinos) de cada região**
    - KR1: saldo calculado para todas as regiões → **5 de 5** (o saldo mensal fica abaixo de 0,5%; o desequilíbrio é interno e do horário de pico)
- **O3 — Dizer a região de uma estação nova**
    - KR1: acurácia ≥ 85% → **98,1%** (validação cruzada em 5 dobras)
    - KR2: ≥ 95% das estações com região → **100%**

## Conteúdo

| Notebook | O que faz |
|:---|:---|
| `00-dicionario-dados` | dicionário das 13 colunas da origem, das 4 derivadas e da coluna da parte → `references/dicionario-de-dados.md` |
| `01-analise-exploratoria` | EDA em 8 etapas (análises iniciais e partição dos arquivos, univariada, bivariada, multivariada, ausentes, outliers, correlação, seleção) |
| `02-ajustes-dados` | regras de limpeza 1 a 7 sobre as 4 partes → `data/processed/viagens_tratadas.parquet` |
| `03-preparacao` | base de estações (regras 8 e 9) e projeção em km → `data/processed/estacoes*.csv` |
| `04-0-modelagem-cluster` | 95 configurações de 9 algoritmos, regra de admissão, escolha pela silhueta → `models/agrupamento.joblib` |
| `04-1-modelagem-cotovelo` | conferência do número de regiões pelo cotovelo |
| `05-avaliacao` | critérios de sucesso, testes, estabilidade, saldo, perfil, impacto → `reports/05-avaliacao.json` |
| `06-implantacao` | classificador de estação nova, linha de base e monitoramento por PSI |

Código de apoio em `src/` (ingestão, carga, projeção, classificador, monitoramento) e
aplicação Streamlit em `src/deployment/app.py`. Cada figura fica em `docs/imagens/<fase>/`
e a tabela que a originou em `reports/tables/<fase>/` (CSV com `;` e vírgula decimal). A
documentação completa por fase do CRISP-DM está em `docs/` (site MkDocs).

## Utilização

Requer o [uv](https://docs.astral.sh/uv/getting-started/installation/). A versão do Python
está fixada em [`.python-version`](.python-version).

```bash
uv sync                      # cria o ambiente e instala as dependências (uv.lock)
uv run pre-commit install    # hooks: ruff + nbstripout

uv run invoke ingestao       # confere (ou baixa) as 4 partes de maio/2023 em data/raw
uv run invoke notebooks      # executa os notebooks 00 a 06 em ordem
uv run invoke notebooks --de 03-preparacao   # recomeça de um notebook

uv run invoke app            # aplicação Streamlit: mapa das regiões e estação nova
uv run invoke docs           # site da documentação em http://127.0.0.1:8000
uv run invoke test           # testes (pytest)
uv run invoke lint           # ruff
```

Os dados brutos (~780 MB) não são versionados: `invoke ingestao` baixa o zip anual de 2023
do [Citi Bike System Data](https://citibikenyc.com/system-data), extrai as quatro partes de
maio e confere o SHA-256 de cada uma. Se as partes já estiverem em `data/raw`, só confere.

## Desenvolvedores

- José Ricardo Teixera Lages Sampaio — exploração e tratamento dos dados
- Gustavo de Oliveira Rocha — exploração e tratamento dos dados
- Dalton Linconl Saraiva Damasceno Lima — treinamento e avaliação do modelo
- Pablo Magalhães Holanda — implantação

## Organização de diretórios

```
.
├── .github/                # Templates de issues/PRs e CODEOWNERS
├── data/                   # Diretório contendo todos os arquivos de dados (Geralmente está no git ignore ou git LFS)
│   ├── external/           # Arquivos de dados de fontes externas
│   ├── processed/          # Arquivos de dados processados
│   └── raw/                # Arquivos de dados originais, imutáveis
├── docs/                   # Documentação do projeto publicada com o MkDocs
├── models/                 # Modelos treinados e serializados, predições ou resumos de modelos
├── notebooks/              # Diretório contendo todos os notebooks utilizados nos passos
├── references/             # Dicionários de dados, manuais e todo o material exploratório
├── reports/                # Análises geradas como html, latex, etc
│   └── figures/            # Imagens utilizadas nas análises
├── src/                    # Código fonte utilizado nesse projeto
│   ├── data/               # Classes e funções utilizadas para download e processamento de dados
│   ├── deployment/         # Classes e funções utilizadas para implantação do modelo
│   └── model/              # Classes e funções utilizadas para modelagem
├── tests/                  # Testes automatizados executados com o pytest
├── .pre-commit-config.yaml # Hooks de qualidade executados antes de cada commit (ruff, nbstripout)
├── .python-version         # Versão do Python utilizada pelo uv para criar o ambiente
├── LICENSE                 # Licença do projeto
├── mkdocs.yml              # Configuração do site de documentação
├── pyproject.toml          # Arquivo de dependências para reprodução do projeto
├── uv.lock                 # Arquivo com subdependências do projeto principal (lockfile do uv)
├── README.md               # Informações gerais do projeto
└── tasks.py                # Arquivo com funções para criação de tarefas utilizadas pelo invoke

```
