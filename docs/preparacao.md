# Preparação dos dados

Esta página descreve **o que foi feito com os dados** entre a origem e a análise: como eles
são materializados, que regras de limpeza foram aplicadas e como a transformação é
conferida.

## Arquitetura em camadas

```mermaid
flowchart TD
    A["Origem S3<br/>zip anual de 2023, 4 CSV de maio"] -->|"src/data/ingestao.py"| B
    B["data/raw<br/>4 CSV imutáveis + manifesto"] -->|"notebook 02"| C
    C["data/processed/viagens_tratadas.parquet<br/>3.445.037 viagens, 11 colunas"] -->|"notebook 03"| D
    D["data/processed/estacoes.csv<br/>1.823 estações (unidade de análise)"]
```

| Camada | Diretório | Papel |
|:---|:---|:---|
| Bruta | `data/raw/202305-citibike-tripdata_{1..4}.csv` | cópia imutável da origem |
| Curada | `data/processed/viagens_tratadas.parquet` | viagens integradas, limpas e tipadas |
| Agregada | `data/processed/estacoes.csv` e `estacoes_preparadas.csv` | uma linha por estação (objetivos 1, 2 e 3) |

## Materialização da camada bruta

As quatro partes de maio são gravadas em `data/raw` exatamente como o Citi Bike as publica
(CSV, uma por arquivo), sem renomear nem converter: o CSV original é a prova do que foi
analisado.

```
data/raw/202305-citibike-tripdata_1.csv   1.000.000 viagens
data/raw/202305-citibike-tripdata_2.csv   1.000.000 viagens
data/raw/202305-citibike-tripdata_3.csv   1.000.000 viagens
data/raw/202305-citibike-tripdata_4.csv     453.144 viagens
data/raw/manifesto_carga.json             SHA-256, linhas e bytes de cada parte
```

A operação é **idempotente**: `src/data/ingestao.py` confere o SHA-256 e o número de linhas
de cada parte contra os valores fixados em `src/config.py`; uma parte que falta é baixada para
um arquivo temporário e só substitui o destino depois de conferida.

!!! note "Decisão técnica"
    A camada curada é gravada em **Parquet** (109 MB) e não em CSV (~600 MB): preserva os
    tipos (data, categoria) e é lida pelo notebook 03 em segundos. A camada agregada volta a
    ser CSV com `;`, porque tem 1.823 linhas e é lida também por gente de negócio.

## Regras de limpeza

As regras 1 a 7 estão em `notebooks/02-ajustes-dados.ipynb` e são aplicadas numa única passada
sobre as quatro partes, sem alterá-las. As regras 8 e 9 atuam sobre a base de estações, em
`notebooks/03-preparacao.ipynb`. O efeito de cada uma fica em
`reports/tables/preparacao/02-ajustes.csv` e `03-selecao-estacoes.csv`.

| # | Regra | Motivo | Efeito |
|:-:|:---|:---|---:|
| 1 | Integrar as 4 partes do mês, conferindo o total contra o manifesto e a unicidade do `ride_id` | cada parte é cortada pela estação de destino; uma parte sozinha dá saldo falso | 3.453.144 viagens |
| 2 | Manter só viagens iniciadas em maio | viagens de março e abril que só terminaram em maio não são o movimento do mês | −163 |
| 3 | Remover viagens sem estação de origem ou de destino | a unidade de análise é a estação: sem estação não há onde contar a viagem | −7.758 |
| 4 | Remover coordenadas fora da área de operação (lat 40,4–41,0; lng −74,3 a −73,6) | a coordenada (0, 0) é erro de registro; a única ocorrência já saiu na regra 3, a regra fica como guarda | −0 |
| 5 | Manter durações de 1 minuto a 24 horas | menos de 1 min é desistência; mais de 24 h é bicicleta não devolvida | −55 |
| 6 | Remover viagens de e para as 5 estações de oficina e depósito (lista explícita) | movimento interno da operação, não do público; "Morgan Ave" tem estações públicas, por isso não se usa padrão de texto | −131 |
| 7 | Selecionar 11 colunas e tipar texto como categoria | os códigos de estação são 1:1 com o nome; `ride_id` já foi conferido | — |
| 8 | Remover estações sem nenhuma origem | Jersey City e Hoboken: as origens estão em outro arquivo, o movimento está pela metade | −38 estações |
| 9 | Remover estações com menos de 1 movimento por dia (31 no mês) | estação temporária ou desativada não justifica parada do caminhão | −0 estações |

Resultado: **3.445.037 viagens (99,77%)** e **1.823 estações**.

O dicionário de dados (`references/dicionario-de-dados.md`, gerado pelo notebook 00) registra
cada coluna da origem e a expressão das colunas derivadas (`duracao_min = ended_at −
started_at`, `distancia_km` por haversine). As colunas da base de estações e a sua regra de
derivação estão em [Entendimento dos dados](entendimento-dados.md#dimensoes-chave).

## Conferências

Validações executadas antes de seguir para a análise:

- **contagem de linhas** — a integração tem exatamente o total do manifesto (3.453.144) e
  nenhum `ride_id` repetido entre as partes;
- **métricas** — a soma das origens e a soma dos destinos da base de estações são, cada uma,
  iguais ao número de viagens da base curada (`assert` no notebook 03);
- **efeito da limpeza** — 1.823 estações de origem e 1.861 de destino depois das regras 1–7;
  1.823 estações depois das regras 8–9 (as 38 removidas somavam 216 movimentos, 0,003%);
- **perfil de qualidade** — a base curada não tem nenhuma célula vazia, toda duração está
  entre 1 min e 24 h e toda coordenada na área de operação (`assert` no notebook 02);
- **projeção** — a distância em km projetada difere da distância real (haversine) em no
  máximo 0,16% em 2.000 pares de estações.

## Agregados

| Agregado | Objetivo | Grão |
|:---|:-:|:---|
| `data/processed/estacoes.csv` | 1, 2, 3 | estação: posição, origens, destinos, movimento, saldo, % membros, % elétricas, duração mediana, x e y em km |
| `data/processed/estacoes_preparadas.csv` | 1 | estação: só `x_km` e `y_km` — a matriz que entra no agrupamento |
| `data/processed/estacoes_regioes.csv` | 1, 2, 3 | estação + região (gerado pelo notebook 04-0) |

### Construir e formatar

- **Construção (3.3):** a base de estações é o atributo derivado central do projeto —
  agregações de origens, destinos, movimento, saldo e perfil por estação.
- **Formatação (3.5):** latitude e longitude viram x e y em km (projeção equirretangular
  centrada no Empire State Building). **Não** há padronização (z-score): os dois eixos já
  estão em km, e padronizar encolheria o eixo norte-sul, fazendo 1 km valer menos numa
  direção que na outra.
- **Codificação de categóricas:** não se aplica ao agrupamento (só entra a posição). O tipo
  de usuário e o de bicicleta viram **percentuais por estação**.
- **Treino e teste:** o agrupamento usa todas as estações; o classificador de estação nova é
  avaliado com validação cruzada estratificada em 5 dobras (notebook 05).

![Projeção em km](imagens/preparacao/projecao-km.png)

## Tratamento de outliers

Os extremos de **duração** que não são deslocamento (menos de 1 min, mais de 24 h) foram
**removidos** — são poucos (55 depois das demais regras). As viagens longas mas plausíveis
(passeios de 1 a 3 horas) foram **mantidas**, e a duração é sempre resumida pela **mediana**.
No grão de estação, o **movimento** tem cauda longa legítima (há estações com 25 mil
movimentos no mês e outras com algumas centenas): nada é removido, e a comparação entre
regiões usa a mediana e um teste não paramétrico (Kruskal-Wallis).

## Reprodução

```bash
uv run invoke ingestao                        # data/raw
uv run invoke notebooks --de 02-ajustes-dados # data/processed
```
