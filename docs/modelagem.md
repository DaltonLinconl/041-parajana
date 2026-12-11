# Modelagem dos dados

Esta página descreve **o desenho do experimento de modelagem**: qual problema o modelo
resolve, sobre que unidade de análise ele opera, quais variáveis entram, qual técnica foi
escolhida e como o resultado é avaliado.

Dois dos três objetivos exigem modelo: o **objetivo 1** (regiões) é um agrupamento, e o
**objetivo 3** (estação nova) é uma classificação sobre as regiões encontradas. O **objetivo
2** (saldo por região) é descritivo: depois que as regiões existem, é uma soma.

## Problema

**Dividir as estações do Citi Bike em regiões geográficas contíguas, de 4 a 12, que sirvam de
região operacional de rebalanceamento** — objetivo 1 dos
[critérios de sucesso](criterios-sucesso.md). Complemento: **dada a posição de uma estação,
dizer a região dela** — objetivo 3.

O agrupamento está em `notebooks/04-0-modelagem-cluster.ipynb` (varredura e escolha) e
`notebooks/04-1-modelagem-cotovelo.ipynb` (conferência pelo cotovelo); o classificador, em
`src/model/regioes.py`, avaliado no notebook 05 e gravado no 06.

## Unidade de análise

Um registro por **estação** (`data/processed/estacoes_preparadas.csv`, 1.823 estações).

A pergunta é sobre **onde** o movimento acontece, e a operação age sobre estações. Agrupar
**viagens** faria cada estação aparecer milhares de vezes com a mesma coordenada: as estações
mais movimentadas virariam nuvens de pontos idênticos que puxariam os centros das regiões para
si, e a silhueta mediria o volume, não a geografia. Com a estação como unidade, cada ponto do
mapa pesa o mesmo, e o movimento fica livre para **descrever** as regiões depois.

## Variáveis

| Critério pede | Variável usada | Observação |
|:---|:---|:---|
| regiões **geográficas** | `x_km` | posição leste-oeste em km a partir do Empire State Building |
| regiões **geográficas** | `y_km` | posição norte-sul em km |
| movimento por região (descrição) | `movimento`, `origens`, `destinos` | **não** entram na distância |
| saldo por região (objetivo 2) | `saldo` | **não** entra na distância |
| — | `pct_membros`, `pct_eletricas`, `duracao_mediana_min` | perfil acrescentado para a pergunta SMART 3; não entra na distância |

`x_km` e `y_km` são derivadas de latitude e longitude: separam o que os graus não separam
corretamente — em Nova York um grau de longitude tem ~84 km e um de latitude ~111 km, então
uma distância em graus subestima o leste-oeste.

### Pré-processamento

- **Projeção em km** (notebook 03): mesma unidade nos dois eixos; erro máximo de 0,16%.
- **Sem padronização**: os eixos já são comparáveis; o z-score distorceria a geografia.
- **Sem codificação de categóricas**: nenhuma categórica entra no modelo.
- **Ausência**: não há — estações sem posição não existem na base (regra 3 do notebook 02).

## Técnica

O dado é **contínuo, espacial e sem rótulo**, com distância euclidiana em km que corresponde
à distância real. Isso pede **agrupamento baseado em distância**. Como cada família entende
"região" de um jeito, cinco foram comparadas:

| Família | Algoritmos | Configurações |
|:---|:---|:-:|
| Centroides | K-Means, Mini Batch K-Means | k = 4 a 12 |
| Hierárquica | Ward, ligação completa, ligação média | k = 4 a 12 |
| Probabilística | Mistura de Gaussianas | k = 4 a 12 |
| Árvore de resumo | Birch | k = 4 a 12 |
| Grafo | Spectral (15 vizinhos) | k = 4 a 12 |
| Densidade | DBSCAN (raio 0,3 a 1 km), HDBSCAN (30 a 200 estações) | 18 + 5 |

```mermaid
flowchart LR
    A["estações<br/>lat, lng"] --> B["projeção<br/>x_km, y_km"]
    B --> C["agrupamento<br/>95 configurações"]
    C --> D["regra de admissão<br/>+ maior silhueta"]
    D --> E["regiões A a E<br/>ordenadas pelo movimento"]
    E --> F["classificador 5-NN<br/>estação nova → região"]
```

Todas as etapas são ajustadas na **base completa** de estações (1.823 pontos — não há custo
que justifique amostrar). As letras das regiões são dadas pela **mediana do movimento por
estação** (A = maior), para que o rótulo arbitrário do algoritmo não chegue ao negócio.

## Avaliação do modelo

| Métrica | Leitura |
|:---|:---|
| Silhueta | maior é melhor (−1 a 1): quão mais perto cada estação está da sua região do que da vizinha |
| Davies-Bouldin | menor é melhor: razão entre a dispersão interna e a separação das regiões |
| Calinski-Harabasz | maior é melhor: variância entre regiões sobre variância dentro delas |
| Inércia (cotovelo) | menor é melhor, mas sempre cai com k: o que importa é onde a queda perde força |
| Acurácia do classificador | maior é melhor: % de estações "novas" (dobra de teste) que caem na região certa |

**Desenho do experimento.** Varredura de k de 4 a 12 (a faixa do Canvas) nos algoritmos com
número de regiões, e dos parâmetros de vizinhança nos de densidade. **Regra de admissão
declarada antes do resultado:** de 4 a 12 regiões, a menor com ao menos 3% das estações,
nenhuma com mais de 50%, no máximo 5% de estações sem região. **Escolha:** a configuração
admitida de maior silhueta. **Conferência:** cotovelo do K-Means de k = 2 a 20 (04-1).
**Classificador:** validação cruzada estratificada em 5 dobras. O número de vizinhos foi
testado de 1 a 21 e comparado com uma árvore de decisão (notebook 05,
`reports/tables/avaliacao/vizinhos.csv`): de 3 a 21 vizinhos a acurácia fica entre 98,0% e
98,4%, diferença menor que o desvio entre as dobras, e a árvore fica em 97,5%, porque corta o
plano com linhas retas e as fronteiras das regiões são curvas. Ficaram os **5 vizinhos**: é
ímpar, o que reduz empates, e a confiança varia de 20 em 20 pontos, então o limiar de fronteira
(80%, 4 de 5 votos) tem leitura direta.

**Resultado.** 95 configurações testadas, 71 admitidas (nenhuma de DBSCAN ou HDBSCAN: a rede
é quase contínua, e eles ou juntam quase tudo ou deixam centenas de estações sem região).
Escolhido: **K-Means com k = 5**, silhueta **0,441**, Davies-Bouldin 0,786.

| Algoritmo (melhor admitido) | k | Silhueta | Davies-Bouldin |
|:---|:-:|:-:|:-:|
| **K-Means** | **5** | **0,441** | **0,786** |
| Spectral | 4 | 0,435 | 0,876 |
| Mini Batch K-Means | 5 | 0,430 | 0,801 |
| Hierárquico (média) | 5 | 0,423 | 0,819 |
| Mistura de Gaussianas | 4 | 0,411 | 0,799 |
| Hierárquico (Ward) | 5 | 0,406 | 0,805 |

![Silhueta por k](imagens/modelagem/silhueta-por-k.png)

O cotovelo do K-Means fica em k = 6, numa região plana entre 5 e 7 (a distância à reta é
0,551, 0,560 e 0,556): o cotovelo e a silhueta concordam que a estrutura natural da rede tem
de 5 a 7 regiões, e a silhueta desempata em 5.

![Cotovelo](imagens/modelagem/cotovelo.png)

!!! warning "Ressalva de métrica"
    Em dado geográfico, uma silhueta alta pode só refletir **a densidade da rede** (áreas com
    muitas estações separadas por rios e parques), e não algo útil para o negócio. Por isso a
    silhueta não é o critério de sucesso principal: o critério crítico é que **o movimento
    — que não entrou no modelo — distinga as regiões**, testado no notebook 05. A acurácia do
    classificador também engana se as regiões forem muito desiguais; o desempate é a
    validação **estratificada** e a menor região com 17% das estações.

## Interpretação do resultado

As regiões são traduzidas para o negócio por:

- **nome operacional** a partir da posição (conferido por `assert` no notebook 05, para não
  descolar se o modelo for retreinado);
- **ordenação pelo movimento por estação** (A = maior);
- **perfil**: estações, % do movimento, saldo, % de membros, % de elétricas, duração mediana.

| Região | Nome | Estações | % do movimento | Movimento por estação (mediana) |
|:-:|:---|:-:|:-:|:-:|
| A | Midtown, Downtown e Williamsburg | 411 (22,5%) | 51,9% | 7.861 |
| B | Upper Manhattan e oeste do Queens | 372 (20,4%) | 20,8% | 2.446 |
| C | Brooklyn — oeste e sul | 318 (17,4%) | 12,6% | 2.377 |
| D | Brooklyn — norte e leste | 317 (17,4%) | 7,0% | 1.080 |
| E | Norte de Manhattan e Bronx | 405 (22,2%) | 7,7% | 1.038 |

![Mapa das regiões](imagens/modelagem/mapa-regioes.png)

## Saídas

| Arquivo | Conteúdo |
|:---|:---|
| `data/processed/estacoes_regioes.csv` | cada estação com a sua região |
| `models/agrupamento.joblib` | K-Means ajustado (k = 5) |
| `models/selecionado.json` | configuração escolhida, métricas e o mapa rótulo → letra |
| `models/classificador_regiao.joblib` | classificador 5-NN (gravado no notebook 06) |
| `reports/tables/modelagem/*.csv` | varredura, melhor por algoritmo, perfil, silhueta por região, cotovelo |
| `docs/imagens/modelagem/*.png` | silhueta por k, mapa das regiões, cotovelo |
