# Entendimento de negócio
## Marcos negociais
???+ abstract "Fase 1: Preparação do ambiente"
    - [x] Criar repositório no GitHub ([projeto_unifor_NaoSupervisionado](https://github.com/rcardoo/projeto_unifor_NaoSupervisionado))
    - [x] Instalar ferramentas do projeto
    

???+ abstract "Fase 2: Entendimento de negócio"
    - [x] Elaborar projeto inicial
    - [x] Produzir relatório mineração dos dados

???+ abstract "Fase 3: Entendimento dos dados"    
    - [x] Gerar conjunto de dados
    - [x] Produzir relatório qualidade dos dados
    - [x] Realizar descrição dos dados
    - [x] Realizar análise exploratória
    - [x] Produzir relatório do entendimento dos dados

???+ abstract "Fase 4: Preparação dos dados"
    - [x] Gerar script de limpeza dos dados
    - [x] Gerar conjunto de dados processado
    - [x] Produzir relatório preparação dos dados

???+ abstract "Fase 5: Modelagem"
    - [x] Gerar desenho do experimento da modelagem
    - [x] Gerar script da modelagem
    - [x] Produzir relatório com os resultados

???+ abstract "Fase 6: Avaliação"
    - [x] Produzir relatório da avaliação dos resultados
    - [x] Produzir relatório das próximas etapas

???+ abstract "Fase 7: Implantação"
    - [x] Gerar desenho da implantação
    - [x] Desenvolver script da implantação
    - [x] Produzir relatório de monitoramento e manutenção dos modelos
    - [x] Produzir relatório final contendo todas as fases anteriores

## Avaliar a situação
Esta seção levanta o que o projeto tem à disposição, o que ele precisa cumprir, o que pode
dar errado e se o benefício compensa o custo:

- Recursos
- Requisitos do projeto
- Riscos
- Análise custo-benefício

### Recursos
Os recursos são uma equipe de quatro pessoas, computadores pessoais, software livre e dados públicos. Não há
orçamento nem infraestrutura de nuvem.

#### Equipe técnica
O entendimento do negócio foi feito pela equipe toda; cada fase seguinte teve responsáveis:

| Nome | Matrícula | Cargo / Função | E-mail |
|:---|:-:|:---|:---|
| José Ricardo Teixera Lages Sampaio | 2651200 | Exploração e tratamento dos dados (entendimento e preparação) | josericardo.barras18@gmail.com |
| Gustavo de Oliveira Rocha | 2650874 | Exploração e tratamento dos dados (entendimento e preparação) | gustavorocha@edu.unifor.br |
| Dalton Linconl Saraiva Damasceno Lima | 2650529 | Treinamento e avaliação do modelo (modelagem e avaliação) | daltonlinconl19@hotmail.com |
| Pablo Magalhães Holanda | 2650484 | Implantação (aplicação, monitoramento e manutenção) | pablomagalhes@gmail.com |

#### Especialistas de negócio
O projeto usa dados abertos do Citi Bike, sem um cliente interno: os especialistas de negócio
são **papéis** da operação de um sistema de bicicletas compartilhadas, e não pessoas nomeadas.
São eles que validam se as regiões fazem sentido na rua (pontes, avenidas, garagens dos
caminhões) e que transformam cada região em rota e meta.

|Nome    |Cargo/ Função|E-mail|
|:-------|:------------|:-----|
|Gerente de operações|Dimensiona caminhões, equipes e docas por região|—|
|Coordenador de rebalanceamento|Define de onde retirar e onde repor bicicletas|—|
|Equipe de planejamento da rede|Decide onde abrir estações novas|—|

#### Equipe de infraestrutura
Não há equipe de infraestrutura separada: o projeto roda localmente, e o responsável pela
implantação cuida do ambiente.

|Nome    |Cargo/ Função|E-mail|
|:-------|:------------|:-----|
|Pablo Magalhães Holanda|Ambiente local (uv, Python 3.12), execução dos notebooks, aplicação Streamlit e site MkDocs|pablomagalhes@gmail.com|

#### Recursos financeiros
O projeto não tem orçamento próprio: roda num computador pessoal (os 3,45 milhões de viagens
cabem em ~1 GB de memória), com software livre (Python, pandas, scikit-learn, MkDocs) e dados
públicos. O custo de **aplicar** as regiões — caminhões, equipes e docas — é da operação e não
foi informado ao projeto (ver [Avaliação](avaliacao.md) e as pendências em
[Critérios de sucesso](criterios-sucesso.md)).

### Requisitos do projeto
Os requisitos vêm do [Canvas do Problema](pbl/canvas-do-problema.md) e foram revistos a cada
encontro.

#### Necessidades de negócio
A operação precisa de **regiões que reflitam onde as viagens começam e terminam**, para
dimensionar caminhões, equipes e docas por região, priorizar as regiões mais carregadas e
saber de onde retirar e onde repor bicicletas. O planejamento precisa saber em que região
uma estação nova vai cair. O detalhamento, em histórias de usuário, está em
[Critérios de sucesso](criterios-sucesso.md).

#### Requisitos funcionais
- agrupar as estações em **4 a 12 regiões** a partir das coordenadas das origens e dos destinos;
- informar, para cada região, o número de estações, as origens, os destinos, o movimento e o
  saldo;
- classificar uma estação nova, dada a posição, numa região existente, e marcar as que ficam
  na fronteira entre duas regiões ou longe da rede atual;
- reprocessar tudo a cada mês novo sem passo manual (`uv run invoke ingestao` e
  `uv run invoke notebooks`).

#### Requisitos técnicos
O projeto é reproduzível de ponta a ponta num computador comum, com as ferramentas abaixo:

|Ferramenta            | Descrição                            |
|:---------------------|:--------------------------------     |
|:simple-github: Git e GitHub|Controle de versões ([repositório](https://github.com/rcardoo/projeto_unifor_NaoSupervisionado)).|
|:simple-uv: uv|Para gerenciamento de libs do projeto.|
|:simple-python: uv python|Controle de versões do python.        |
|:simple-jupyter:Jupyter notebook|Ambiente para escrever os scripts necessários.|
|:fontawesome-solid-list-check: Python|Realizar as atividades de ETL, análise exploratória dos dados e construção de modelos preditivos, bem como atividades relacionadas.|
|:material-bookshelf: Bibliotecas|pandas, numpy, pyarrow, scipy, scikit-learn, matplotlib, seaborn, streamlit, mkdocs-material.|

#### Requisitos legais e éticos
| Requisito | Situação no projeto |
|:---|:---|
| Licença de uso dos dados | *Citi Bike Data License Agreement*: uso livre, com citação da fonte (feita em [Fonte dos dados](fonte-dados.md) e no relatório final) |
| Dados pessoais (LGPD) | não se aplica: a base não tem nome, documento, cartão nem identificador de usuário; `ride_id` identifica a viagem, não a pessoa |
| Reidentificação | risco baixo: o grão publicado pelo projeto é a **estação**, agregada no mês, e nenhuma viagem individual sai do repositório |
| Equidade entre regiões | priorizar as regiões de maior movimento pode piorar o serviço na periferia (regiões D e E, com mais elétricas). Contingência: todas as regiões continuam com rota, e as de menor movimento servem ao planejamento para avaliar subutilização (ver Riscos) |
| Transparência | as regras de limpeza, a regra de admissão do modelo e as limitações estão documentadas e são reprodutíveis (`uv run invoke notebooks`) |

#### Requisitos de dados
O arquivo mensal de viagens do Citi Bike (maio de 2023, quatro partes em CSV), com estação,
latitude e longitude de origem e de destino, início e fim da viagem, tipo de bicicleta e tipo
de usuário. A carga é conferida por SHA-256 e número de linhas (`src/data/ingestao.py`) e o
dicionário está em `references/dicionario-de-dados.md`. A capacidade (número de docas) de
cada estação, do feed GBFS, não faz parte da base e ficou como pendência de dados.

### Riscos
Os riscos foram levantados no Canvas (seção 10) antes da modelagem.

Riscos deste projeto e plano de contingência:

| Risco | Probabilidade | Contingência | O que aconteceu |
|:---|:-:|:---|:---|
| Coordenadas e durações com erro (GPS das elétricas, bicicletas não devolvidas) | alta | regras de limpeza com motivo e contagem (notebook 02); posição da estação pela mediana | 0,23% das viagens removidas |
| A base não representar o mês inteiro | média | conferir volume e período de cada arquivo antes de analisar | **ocorreu:** as 4 partes são cortadas pela estação de destino; resolvido integrando as 4 |
| Silhueta alta só por refletir a densidade da rede | média | movimento fora da distância; teste estatístico independente | o movimento distingue as regiões (p ≈ 0) |
| Regiões que não cabem na frota | média | faixa de 4 a 12 regiões como regra de admissão declarada antes | 5 regiões |
| Um mês não representar o ano | alta | monitoramento mensal com PSI e retreinamento por gatilho | declarado como limitação |
| Priorizar só as regiões centrais piorar o serviço na periferia | média | as regiões de menor movimento também recebem rota; o planejamento as usa para avaliar subutilização | declarado como risco ético |

### Plano do projeto

| Fase CRISP-DM | Entregas | Notebook / página | Encontro | Período | Responsáveis |
|:---|:---|:---|:-:|:-:|:---|
| 1. Entendimento do negócio | Canvas, Quadro PBL, critérios de sucesso, esta página | `docs/pbl/`, `docs/criterios-sucesso.md` | 1 | 25/11/2026 | equipe |
| 2. Entendimento dos dados | ingestão conferida, dicionário, EDA em 8 etapas, qualidade | `src/data/ingestao.py`, `00`, `01` | 2 | 25/11 a 27/11/2026 | José Ricardo e Gustavo |
| 3. Preparação dos dados | integração, limpeza, base de estações, projeção em km | `02`, `03` | 2 | 30/11 a 01/12/2026 | José Ricardo e Gustavo |
| 4. Modelagem | varredura de 95 configurações, cotovelo, escolha | `04-0`, `04-1` | 3 | 02/12 a 03/12/2026 | Dalton |
| 5. Avaliação | critérios, revisão do processo, decisão | `05` | 3 | 04/12 a 05/12/2026 | Dalton |
| 6. Implantação | classificador, aplicação, monitoramento, relatório final e apresentação | `06`, `src/deployment/app.py`, `docs/relatorio-final.md` | 4 | 06/12 a 07/12/2026 | Pablo |

### Análise custo-benefício
O benefício esperado é operacional: concentrar caminhões, equipes e docas onde está o
movimento. O resultado mostra que a região A (Midtown, Downtown e Williamsburg) tem **22,5% das
estações e 51,9% das origens e destinos**: numa frota de 10 caminhões alocada pela demanda,
cerca de 5 iriam para A, contra 2 numa divisão por igual. O custo de produzir e manter o
modelo é baixo (dados abertos, um computador, reprocessamento mensal automatizado). A análise
financeira em moeda ficou fora do escopo por falta do custo por rota e do valor da viagem
perdida; a [Avaliação](avaliacao.md) deixa a conta pronta como ponto de equilíbrio.

## Mineração de dados
A meta de mineração é um **agrupamento** (aprendizado não supervisionado) das estações pela
**posição** (x e y em km), comparando algoritmos de centroides, hierárquicos, probabilísticos,
de grafo e de densidade na mesma régua (silhueta), com uma regra de admissão declarada antes
do resultado (4 a 12 regiões, a menor com ao menos 3% das estações, nenhuma com mais de 50%,
no máximo 5% de estações sem região). O movimento não entra na distância: ele descreve e
ordena as regiões, e um teste estatístico confere se as distingue. Complementa o agrupamento
um **classificador** (5 vizinhos mais próximos) que atribui uma estação nova a uma região,
avaliado por validação cruzada (meta de acurácia ≥ 85%). Os dados brutos ficam em `data/raw`
(imutáveis); a base curada e a de estações, em `data/processed`.

Não há Data Warehouse: as camadas ficam em arquivos do próprio projeto (`data/raw`,
`data/processed`, `models/` e `reports/`; os CSV brutos são baixados de novo pela ingestão), e o site MkDocs é o ponto de consulta
para quem não roda os notebooks. Como os dados são públicos e não têm dado pessoal, não há
controle de acesso. Os requisitos legais e éticos estão em
[Requisitos do projeto](#requisitos-legais-e-eticos).
