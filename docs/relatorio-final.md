# Relatório final

**Regiões de maior movimentação do Citi Bike — maio de 2023**

## 1. Resumo

O Citi Bike, sistema de bicicletas compartilhadas de Nova York, rebalanceia a frota com
caminhões e equipes que hoje são distribuídos sem uma divisão da rede baseada na demanda.
Este projeto dividiu as **1.823 estações** ativas em maio de 2023 em **5 regiões
geográficas** e mostrou que elas separam onde o sistema é usado: a **região A** (Midtown,
Downtown e Williamsburg) tem **22,5% das estações e 51,9% do movimento**, com 7,6 vezes o
movimento por estação da região menos usada. Os **9 critérios de sucesso** definidos antes da
modelagem foram atendidos, e a entrega — mapa, perfil das regiões e um classificador de
estação nova — está numa aplicação Streamlit, com monitoramento mensal.

## 2. Contexto e problema

Estações vazias (sem bicicleta para retirar) e cheias (sem doca para devolver) são a
principal reclamação de usuários de sistemas de bicicleta compartilhada, e o rebalanceamento
é o maior custo operacional. Sem uma divisão da rede pelo uso, caminhões e equipes tendem a
ser repartidos por igual entre bairros de demanda muito diferente. O problema foi estruturado
no [Canvas do Problema](pbl/canvas-do-problema.md) e acompanhado no
[Quadro PBL](pbl/quadro-pbl.md).

## 3. Objetivos

| # | Objetivo | Critério crítico |
|:-:|:---|:---|
| 1 | Dividir as estações em 4 a 12 regiões geográficas em que o movimento seja diferente | razão de medianas ≥ 1,3 e p < 0,05; regiões prioritárias com ≤ 30% das estações e ≥ 40% do movimento |
| 2 | Calcular o saldo (origens − destinos) de cada região | — |
| 3 | Dizer em que região cai uma estação nova | acurácia ≥ 85% |

Detalhes em [Critérios de sucesso](criterios-sucesso.md).

## 4. Dados

[Citi Bike System Data](fonte-dados.md), maio de 2023: **3.453.144 viagens** em quatro
arquivos CSV, com estação, horário e coordenadas de origem e destino, tipo de usuário e de
bicicleta. Dado público, sem informação pessoal.

**Descoberta que mudou a base.** As quatro partes do mês não são cortadas pelo tempo, e sim
pela **estação de destino**: a parte 1 tem 24 estações sem nenhuma chegada. Usar uma parte só
daria um saldo falso; a base passou a integrar as quatro partes, conferidas por SHA-256 e
número de linhas (tarefa 3.4 do CRISP-DM).

## 5. Análise exploratória

- **Concentração**: 10% das estações respondem por 36% do movimento; 30%, por 72%.
- **Origens e destinos andam juntos** por estação (Spearman 0,999): o mês quase se equilibra.
- **Ausência estrutural**: as 7.758 viagens sem estação são quase todas em bicicleta
  elétrica, devolvida fora de uma doca.
- **Outliers por domínio, não pelo IQR**: o IQR cortaria ~6% das viagens, quase todas
  passeios reais.

Detalhes em [Análise exploratória](analise-exploratoria.md).

## 6. Preparação

Nove regras documentadas, com o efeito de cada uma: **3.445.037 viagens (99,77%)** e
**1.823 estações**. A unidade de análise é a **estação**; a posição foi projetada em km
(erro ≤ 0,16%) e não padronizada. Detalhes em [Preparação dos dados](preparacao.md).

## 7. Modelagem

95 configurações de 9 algoritmos (centroides, hierárquicos, probabilístico, árvore, grafo,
densidade), com a **regra de admissão declarada antes** do resultado. **71 admitidas;
escolhido K-Means com k = 5** (silhueta 0,441), confirmado pelo cotovelo (plano entre 5 e
7). O movimento **não entrou** na distância — só a posição —, para que o teste "o movimento
distingue as regiões" não fosse circular. Detalhes em [Modelagem dos dados](modelagem.md).

![Mapa das regiões](imagens/modelagem/mapa-regioes.png)

## 8. Resultados

| Região | Nome | % das estações | % do movimento | Mov./estação (mediana) |
|:-:|:---|:-:|:-:|:-:|
| A | Midtown, Downtown e Williamsburg | 22,5% | 51,9% | 7.861 |
| B | Upper Manhattan e oeste do Queens | 20,4% | 20,8% | 2.446 |
| C | Brooklyn — oeste e sul | 17,4% | 12,6% | 2.377 |
| D | Brooklyn — norte e leste | 17,4% | 7,0% | 1.080 |
| E | Norte de Manhattan e Bronx | 22,2% | 7,7% | 1.038 |

- O movimento difere entre as regiões (Kruskal-Wallis, p ≈ 1e-172); só os pares B×C e D×E
  não se distinguem depois da correção de Bonferroni.
- As regiões são **estáveis** (índice de Rand ajustado médio de 0,98 em reamostras).
- Uma estação nova cai na região certa em **98,1%** dos casos (validação cruzada).
- O **saldo mensal** de todas as regiões fica abaixo de 0,5% do movimento: o desequilíbrio é
  **interno** às regiões e do horário de pico, não entre regiões no mês.
- **Perfil**: na região E, 76% das viagens são em bicicleta elétrica; em D, 25% são de
  usuários avulsos.

## 9. Impacto para o negócio

Uma frota de 10 caminhões repartida pela demanda poria ~5 na região A e menos de 1 em D e E,
contra 2 por região numa divisão por igual. A conta financeira (custo da rota ÷ valor da
viagem perdida) está pronta e aguarda os dois valores da operação. Detalhes em
[Avaliação dos resultados](avaliacao.md).

## 10. Implantação

Aplicação Streamlit (mapa, perfil e classificação de estação nova), tabela de estações com
região em CSV e um pipeline mensal (`invoke ingestao` + `invoke notebooks`). O desvio é
medido por **PSI** contra a linha de base de maio (0,0005 entre as quinzenas; atenção a
partir de 0,10). Detalhes em [Implantação](implantacao.md).

## 11. Limitações e próximos passos

| Limitação | Próximo passo |
|:---|:---|
| Regiões atravessam o East River (distância em linha reta) | distância de rua, ou restrição de contiguidade |
| Saldo mensal não captura o pico | saldo por faixa horária |
| Jersey City e Hoboken excluídas | incluir o arquivo de Jersey City |
| Um só mês | monitoramento mensal e retreino por estação do ano |
| Sem custo por rota e valor da viagem | obter com operações e financeiro |

## Lições aprendidas (CRISP-DM 6.4)

- **Conferir a base antes de acreditar no nome do arquivo.** "Parte 1" parecia a primeira
  quinzena; o cruzamento de origens e destinos por estação mostrou que não era.
- **Declarar metas e regra de escolha antes de ver o resultado** tornou a avaliação objetiva
  e impediu escolher o algoritmo pelo número mais bonito.
- **Manter a variável de negócio fora do modelo** é o que permite usá-la como teste.
- **Escrever o objetivo no grão de tempo da decisão.** O saldo foi pedido por mês por ser
  fácil de calcular; a decisão de rebalanceamento acontece na hora do pico.
- **Remover por lista explícita, não por padrão de texto**: "Morgan" pegava estações
  públicas da Morgan Ave.

## Recomendações

1. Adotar as 5 regiões para a **alocação mensal** de caminhões, equipes e docas, priorizando
   a região A.
2. Abrir a próxima iteração com o **saldo por faixa horária** e uma distância que respeite os
   rios — os dois pontos que limitam o uso para roteirização diária.
3. Rodar o pipeline todo mês e retreinar quando o PSI passar de 0,25 ou mais de 5% das
   estações forem novas.
