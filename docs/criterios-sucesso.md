# Critérios de sucesso

O sucesso do projeto é dado à completude dos objetivos de negócio definidos a seguir. Cada
objetivo está descrito no formato de história de usuário (**Como** / **Quero** / **Para** /
**Objetivo**), acompanhado dos respectivos critérios de aceite.

## Visão geral

| # | Objetivo de negócio | Solicitante (papel) | Entrega principal |
|:-:|:---|:---|:---|
| 1 | Identificar as regiões de maior concentração de origens e destinos | Gerente de operações | Mapa e perfil das regiões (notebooks 04-0 e 05) |
| 2 | Apontar onde o saldo de bicicletas fica desequilibrado | Coordenador de rebalanceamento | Saldo por região (notebook 05) |
| 3 | Classificar uma estação nova numa região existente | Equipe de planejamento da rede | Classificador e aplicação (notebook 06 e `src/deployment/app.py`) |

---

## 1. Regiões de maior concentração de movimento

???+ success "Regiões de maior concentração de movimento"
    **Como** gerente de operações<br>
    **Quero** saber em que regiões as viagens começam e terminam com mais frequência<br>
    **Para** dimensionar caminhões, equipes e docas por região<br>
    **Objetivo** concentrar o esforço de rebalanceamento onde está a maior parte do movimento

    **Critérios de aceite:**

    - [x] As estações são agrupadas em 4 a 12 regiões geográficas, e a menor delas tem ao menos 3% das estações
    - [x] O movimento por estação distingue as regiões: razão ≥ 1,3 entre a maior e a menor mediana, com p < 0,05
    - [x] As regiões de maior movimento, somando no máximo 30% das estações, concentram ao menos 40% das origens e destinos

    **Entrega:** mapa e perfil das regiões em `docs/imagens/modelagem/mapa-regioes.png`,
    `reports/tables/modelagem/perfil-regioes.csv` e `reports/tables/avaliacao/perfil.csv`;
    estações com região em `data/processed/estacoes_regioes.csv`.

## 2. Saldo de bicicletas por região

???+ success "Saldo de bicicletas por região"
    **Como** coordenador de rebalanceamento<br>
    **Quero** ver, para cada região, a diferença entre as saídas e as chegadas<br>
    **Para** decidir de onde retirar e onde repor bicicletas<br>
    **Objetivo** reduzir estações vazias e docas lotadas

    **Critérios de aceite:**

    - [x] Cada região tem o seu saldo (origens − destinos) calculado sobre todas as viagens válidas do mês
    - [x] As regiões com saldo acima de 2% do seu movimento são apontadas como doadoras ou receptoras

    **Entrega:** `reports/tables/avaliacao/saldo.csv` e a seção de saldo da
    [Avaliação](avaliacao.md).

    !!! warning "Ressalva"
        Nenhuma região passou de 2%: no mês, quase tudo o que sai de uma região volta a ela
        (o maior saldo é o da região C, receptora, com 0,4% do movimento). O critério foi
        atendido como foi escrito, mas **não responde** à dor do Canvas — estações vazias na
        hora do pico —, porque o saldo mensal cancela o da manhã com o da tarde. O que falta é
        o saldo por faixa horária, registrado como próxima etapa. O que foi entregue no lugar:
        a prova de que o desequilíbrio é interno a cada região (a rota não precisa cruzar
        regiões).

## 3. Classificar uma estação nova

???+ success "Classificar uma estação nova"
    **Como** equipe de planejamento da rede<br>
    **Quero** informar as coordenadas de uma estação nova e saber a que região ela pertence<br>
    **Para** já incluí-la na rota e nas metas da região certa<br>
    **Objetivo** manter as regiões em uso à medida que a rede cresce

    **Critérios de aceite:**

    - [x] Uma estação nova cai na região certa em ao menos 85% dos casos (validação cruzada)
    - [x] Ao menos 95% das estações atuais recebem uma região (cobertura)

    **Entrega:** notebook `notebooks/06-implantacao.ipynb`, função `classificar` em
    `src/model/regioes.py` e a aplicação `src/deployment/app.py` (`uv run invoke app`).

---

## Consolidado dos critérios de aceite

| Objetivo | Critérios de aceite | Concluídos | Observação |
|:---|:-:|:-:|:---|
| 1. Regiões de maior concentração de movimento | 3 | 3 | região A: 22,5% das estações e 51,9% do movimento; razão de 7,6 |
| 2. Saldo de bicicletas por região | 2 | 2 | nenhuma região acima de 2%: ver ressalva |
| 3. Classificar uma estação nova | 2 | 2 | acurácia de 98,1% e cobertura de 100% |
| **Total** | **7** | **7** | ver [Avaliação](avaliacao.md) |

## Pendências de dados

Critérios em aberto que **não dependem de análise**, e sim de dado que não veio na origem.
Registre aqui para que a conversa com a área provedora tenha uma lista objetiva.

| # | Pendência | Destrava |
|:-:|:---|:---|
| 1 | Capacidade (número de docas) de cada estação, do feed GBFS `station_information` | normalizar o movimento pela capacidade e apontar estações saturadas |
| 2 | Viagens que começam em Jersey City e Hoboken (arquivo `JC-202305-citibike-tripdata`) | incluir as 38 estações de Nova Jersey nas regiões |
| 3 | Custo mensal de uma rota de rebalanceamento e valor de uma viagem perdida | impacto financeiro em moeda (hoje expresso como ponto de equilíbrio) |
| 4 | Viagens de outros meses | confirmar se as regiões se mantêm fora da primavera |

!!! info "Fonte"
    Critérios definidos a partir do [Canvas do Problema](pbl/canvas-do-problema.md), versão 1.1
    (seções 4 e 6), e do [Quadro PBL](pbl/quadro-pbl.md), encontros 1 e 2.
