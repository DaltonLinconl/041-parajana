# Dicionário de dados

> Gerado pelo notebook `notebooks/00-dicionario-dados.ipynb`. Não edite à mão.

Base: as 4 partes de maio de 2023 em `data/raw/` — 3.453.144 viagens × 13 colunas de origem.
Cada linha é **uma viagem** (`ride_id`).

| Coluna | Tipo | Descrição | Valores |
|:---|:---|:---|:---|
| `ride_id` | Identificador | Código único da viagem | 3453144 valores distintos |
| `rideable_type` | Nominal | Tipo de bicicleta: clássica (classic_bike) ou elétrica (electric_bike) | ['classic_bike', 'electric_bike'] |
| `started_at` | Temporal | Data e hora em que a bicicleta foi retirada | ['2023-03-18 16:08:13.698000', '2023-05-31 23:58:18.192000'] |
| `ended_at` | Temporal | Data e hora em que a bicicleta foi devolvida | ['2023-05-01 00:00:06.723000', '2023-05-31 23:59:58.156000'] |
| `start_station_name` | Nominal | Nome da estação de retirada (origem) | 1825 categorias |
| `start_station_id` | Identificador | Código da estação de retirada | 1905 valores distintos |
| `end_station_name` | Nominal | Nome da estação de devolução (destino) | 1866 categorias |
| `end_station_id` | Identificador | Código da estação de devolução | 1944 valores distintos |
| `start_lat` | Contínua | Latitude da origem, em graus | [40.633385, 40.88226] |
| `start_lng` | Contínua | Longitude da origem, em graus | [-74.026823, -73.88145] |
| `end_lat` | Contínua | Latitude do destino, em graus | [0.0, 40.88226] |
| `end_lng` | Contínua | Longitude do destino, em graus | [-74.071061, 0.0] |
| `member_casual` | Nominal | Tipo de usuário: membro (assinante anual) ou avulso (casual) | ['member', 'casual'] |
| `arquivo` | Nominal | Parte do arquivo mensal em que a viagem veio (1 a 4); acrescentada na carga | [1, 2, 3, 4] |
| `duracao_min` | Contínua | Derivada: duração da viagem em minutos (ended_at − started_at) | [0.129733, 72567.744283] |
| `distancia_km` | Contínua | Derivada: distância em linha reta entre origem e destino, em km (haversine) | [0.0, 8662.662365] |
| `hora_inicio` | Discreta | Derivada: hora do dia em que a viagem começou (0 a 23) | [0.0, 23.0] |
| `dia_semana` | Discreta | Derivada: dia da semana do início (0 = segunda, 6 = domingo) | [0.0, 6.0] |
