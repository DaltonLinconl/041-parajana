# Canvas do Problema

> Preenchido no Encontro 1 e revisado a cada encontro. É o artefato de rastreabilidade
> entre o pedido de quem demanda o projeto e o que a equipe efetivamente fez.

**Equipe:** José Ricardo, Gustavo, Dalton e Pablo · **Trilha:** Mobilidade urbana — agrupamento geográfico ·
**Versão:** 1.1 · **Data:** 27/11/2026

---

## 1 · Contexto de negócio

Um sistema de bicicletas compartilhadas (o Citi Bike, de Nova York, cujas viagens são dados
abertos) tem cerca de 1.850 estações em Manhattan, Brooklyn, Queens e Bronx. A **equipe de
operações** decide onde reabastecer e recolher bicicletas (o *rebalanceamento*), onde ampliar
docas e onde abrir estações novas. A **equipe de planejamento** decide a expansão da rede.
Nenhuma das duas trabalha estação por estação: as rotas dos caminhões e as metas são definidas
por **região**.

## 2 · A dor

Hoje as regiões operacionais são recortes administrativos (bairros, *boroughs*) que não
refletem onde as viagens de fato começam e terminam. Uma região grande demais mistura estações
lotadas com estações ociosas; uma pequena demais não justifica um caminhão. O resultado são
estações vazias na hora do pico em umas áreas e docas cheias, sem vaga para devolver, em
outras.

## 3 · Objetivo de negócio

Redesenhar as **regiões operacionais a partir das coordenadas geográficas das origens e dos
destinos das viagens**, identificando as regiões de maior concentração de movimento, para que
a operação dimensione caminhões, equipes e docas por região e priorize as regiões mais
carregadas.

## 4 · Critério de sucesso do negócio

| Métrica | Meta |
|:---|:---|
| Concentração do movimento nas regiões prioritárias | as regiões de maior movimento, somando no máximo 30% das estações, concentram ao menos 40% das origens e destinos |
| Regiões operáveis | de 4 a 12 regiões, cada uma atendível por uma rota de rebalanceamento |
| Diferença de carga entre regiões | a região mais movimentada tem, por estação, ao menos 1,3× o movimento da menos movimentada (teste estatístico com p < 0,05) |

## 5 · Meta de mineração

**Agrupamento** (aprendizado não supervisionado) das estações pelas suas coordenadas
geográficas, comparando algoritmos de centroides, hierárquicos, probabilísticos, de grafo e de
densidade na mesma régua (silhueta). O movimento (origens, destinos e saldo) **não entra na
distância**: ele descreve e ordena as regiões depois. Um **classificador** atribui estações
novas às regiões. Ficam de fora: previsão de demanda por hora, roteirização dos caminhões e
análise de trajetos (pares origem → destino).

## 6 · Critério de sucesso técnico

| Critério | Valor | Peso |
|:---|:---|:---|
| Número de regiões | 4 a 12 | crítico |
| Menor região | ao menos 3% das estações | crítico |
| O movimento distingue as regiões | razão ≥ 1,3 entre a maior e a menor mediana, p < 0,05 | crítico |
| Estação nova classificável | acurácia ≥ 85% em validação cruzada | crítico |
| Separação geométrica | silhueta ≥ 0,25 | não crítico |
| Cobertura | ao menos 95% das estações recebem região | não crítico |

Um critério crítico reprovado barra a implantação.

## 7 · Entidade de análise

**A estação.** Cada linha da base do modelo é uma estação, com a sua posição (latitude e
longitude) e o total de viagens que começaram e terminaram nela. A viagem (uma linha da base
bruta) não serve como unidade: são 3,45 milhões de registros que se repetem nas mesmas ~1.850
coordenadas, o que faria as estações mais movimentadas virarem nuvens de pontos idênticos e a
distância entre eles perder o sentido.

## 8 · Fonte e volume dos dados

| Item | Valor |
|:---|:---|
| Origem | Citi Bike System Data — viagens de maio de 2023 |
| Acesso | download público em `s3.amazonaws.com/tripdata` (zip anual de 2023, com um zip por mês) |
| Volume | 3.453.144 viagens × 13 colunas em 4 partes CSV · ~675 MB |
| Período | maio de 2023 (com 163 viagens iniciadas antes, que ficaram abertas) |
| Permissões | Citi Bike Data License Agreement: uso livre, com citação da fonte |
| Dado pessoal | não: a base não traz cliente, apenas o tipo de usuário (membro ou avulso) |

## 9 · Perguntas orientadas a dados (SMART)

1. Quais regiões de Nova York concentraram as origens e os destinos das viagens de maio de 2023, e que fração do movimento total cada uma respondeu?
2. Em quais regiões o saldo entre saídas e chegadas de maio de 2023 ficou desequilibrado, indicando onde o rebalanceamento de bicicletas é mais necessário?
3. O perfil das viagens de maio de 2023 (membro × avulso, bicicleta elétrica × clássica) difere entre as regiões de maior e de menor movimento?

## 10 · Restrições e riscos

| Tipo | Descrição |
|:---|:---|
| **Orçamentária** | uma rota de rebalanceamento por região: mais de 12 regiões não cabe na frota |
| **Legal** | licença da Citi Bike exige citar a fonte; não há dado pessoal (LGPD não se aplica) |
| **Ética** | priorizar só as regiões de maior movimento pode piorar o serviço em bairros periféricos já menos atendidos |
| **Temporal** | um único mês (primavera): o padrão de inverno e de férias pode ser diferente |
| **Qualidade** | estações ausentes, coordenadas erradas, viagens de segundos e de dias, bicicletas elétricas com GPS impreciso |
| **Metodológica** | silhueta alta em dado geográfico pode só refletir a densidade da rede; o movimento não pode entrar na distância e depois ser usado para provar que as regiões diferem |

## 11 · Ação esperada com o resultado

A operação redesenha as rotas de rebalanceamento por região, aloca mais caminhões e docas nas
regiões de maior concentração, e usa o saldo de cada região para decidir de onde retirar e
onde repor bicicletas. O planejamento usa as regiões de menor movimento para avaliar onde a
rede está subutilizada, e o classificador para encaixar estações novas.

---

## Revisões do Canvas

| Encontro | O que mudou | Motivo |
|:-:|:---|:---|
| 1 | Versão inicial | — |
| 2 | Entidade de análise: estação, e não viagem | a exploração mostrou milhões de viagens repetindo ~1.850 coordenadas |
| 2 | Fonte: as 4 partes do mês, e não só a parte 1 | a EDA mostrou que as partes são cortadas pela estação de destino; uma parte sozinha dá saldo errado |

Um Canvas que não muda entre encontros é sinal de que ninguém o consultou.
