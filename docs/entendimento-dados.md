# Entendimento dos dados

Esta página responde a três perguntas sobre o conjunto de dados: **o que existe**, **em que
qualidade** e **o que isso impede ou permite** dentro dos objetivos do projeto.

## Dados iniciais

As quatro partes de maio de 2023 do Citi Bike System Data (ver [Fonte dos dados](fonte-dados.md)),
conferidas por SHA-256 em `data/raw/manifesto_carga.json`. A apuração desta página está em
`notebooks/00-dicionario-dados.ipynb` (dicionário) e `notebooks/01-analise-exploratoria.ipynb`
(descrição, exploração e qualidade). O dicionário completo está em
`references/dicionario-de-dados.md` e `data/processed/dicionario.csv`.

## Descrição dos dados

### Grão

Cada linha é uma **viagem** (`ride_id`), e o `ride_id` é único nas quatro partes juntas
(3.453.144 viagens, nenhuma repetida).

A tabela é **achatada**: embute duas vezes a dimensão estação (origem e destino, cada uma com
nome, código, latitude e longitude), a dimensão tempo (início e fim), o tipo de bicicleta e o
tipo de usuário. Não existe tabela de estações: ela foi **construída** a partir das viagens
(notebook 03).

### Grupos de colunas

| Dimensão | Exemplos de colunas |
|:---|:---|
| Estação de origem | `start_station_name`, `start_station_id`, `start_lat`, `start_lng` |
| Estação de destino | `end_station_name`, `end_station_id`, `end_lat`, `end_lng` |
| Tempo | `started_at`, `ended_at` |
| Perfil da viagem | `rideable_type`, `member_casual` |
| Métricas | contagem de viagens; `duracao_min` e `distancia_km` (derivadas) |

### Cobertura frente aos critérios de sucesso

| Requisito | Situação |
|:---|:---|
| Posição de cada estação (objetivo 1) | **atendida** — mediana das coordenadas das viagens; dentro da estação a posição praticamente não varia |
| Origens e destinos por estação (objetivos 1 e 2) | **atendida** — com as 4 partes juntas; com uma parte só seria **inviável** |
| Perfil de uso por região (pergunta SMART 3) | **atendida** — tipo de usuário e de bicicleta em todas as viagens |
| Saldo na hora do pico (dor do Canvas) | **parcial** — o horário existe, mas o objetivo 2 foi definido no mês; fica como próxima etapa |
| Estações de Jersey City e Hoboken | **inviável com esta base** — só aparecem como destino |
| Capacidade das estações (docas) | **inviável** — não vem na base (feed GBFS) |

## Qualidade dos dados

### Valores sentinela

A base não usa códigos de sentinela: a ausência é gravada como célula vazia. Os casos que
funcionam como sentinela são:

| Sentinela | Significado |
|:---|:---|
| estação vazia com coordenada preenchida | elétrica retirada ou largada fora de uma doca (25 viagens) |
| coordenada `(0, 0)` | erro de registro: o ponto fica no Golfo da Guiné (1 viagem, no destino) |
| estações "Morgan Loading Docks", "Shop Morgan" etc. | não são estações do público, e sim oficina e depósito da operação |

As regras que tratam esses casos estão no notebook 02 (regras 3, 4 e 6). Exceção deliberada:
"Morgan Ave & …" são estações **públicas** do Brooklyn e **não** são removidas — por isso a
lista de estações operacionais é explícita (`src/config.py`), e não um padrão de texto.

### Achados que mudam a análise

1. **As quatro partes do mês são cortadas pela estação de destino, não pelo tempo.** Na parte
   1, 24 estações têm zero destinos e centenas de origens; as partes 1 e 2 se sobrepõem no
   tempo. → A base passou a ser as quatro partes integradas (notebook 02); com elas, origens
   e destinos de cada estação ficam quase iguais no mês (Spearman 0,999).
2. **A ausência de estação é estrutural, não aleatória** (0,24% das viagens): as viagens sem
   destino duram ~110 minutos (contra 10) e dois terços são elétricas — bicicletas não
   devolvidas numa doca. → Removidas, porque não há estação onde contá-las; a perda é
   registrada.
3. **41 estações só aparecem como destino** — quase todas de Jersey City e Hoboken, cujas
   origens estão num arquivo separado. → Ficam fora da base de estações (notebook 03); a
   limitação é declarada.
4. **Durações de cauda longa**: a viagem típica dura 10 minutos, mas há viagens de segundos e
   de 50 dias. O IQR marcaria ~6% das viagens, quase todas passeios legítimos. → A limpeza
   usa limites de domínio (1 min e 24 h), e a mediana é a medida de centro.
5. **Ida e volta à mesma estação** (3,3% das viagens, distância zero) é comportamento real de
   passeio. → Mantida.
6. **O código da estação perde o zero final** se lido como número (`6364.10` vira `6364.1`)
   e passa a não casar com a mesma estação lida como texto. → Lido como texto; e, como é 1:1
   com o nome, o nome é a chave.

## Dimensões-chave

A **estação** não existe como tabela na origem: é derivada das viagens, e sustenta sozinha os
três objetivos.

| Valor | Descrição | Regra de derivação |
|:---|:---|:---|
| `lat`, `lng` | posição da estação | mediana das coordenadas de todas as viagens que saem ou chegam nela (descarta o ruído do GPS das elétricas) |
| `movimento` | uso da estação | origens + destinos no mês |
| `saldo` | desequilíbrio | origens − destinos (positivo: sai mais bicicleta do que chega) |
| `x_km`, `y_km` | posição para o algoritmo | projeção equirretangular centrada no Empire State Building; erro máximo de 0,16% frente à distância real |

## Limitações

- **Jersey City e Hoboken** ficam fora (objetivos 1 e 3): as origens estão no arquivo `JC-…`,
  não incluído. Pendência registrada em [Critérios de sucesso](criterios-sucesso.md).
- **Um só mês** (objetivos 1 e 2): maio é primavera; o padrão de inverno e de férias pode ser
  outro. O monitoramento mensal (notebook 06) existe para detectar isso.
- **Sem capacidade das estações** (objetivo 2): sem o número de docas, não dá para dizer se
  uma estação está saturada, só quanto ela é usada.
- **O saldo do mês cancela o do pico** (objetivo 2): o critério foi definido no mês; o saldo
  por faixa horária é próxima etapa.
