# Quadro PBL — os encontros

> Preenchido no início de cada encontro. É a evidência do raciocínio, não do resultado.
>
> **Regra do quadro:** uma hipótese só sai da coluna 2 quando houver evidência que a
> confirme (vira Fato) ou que a refute (vira nota de rodapé no relatório). Hipóteses
> derrubadas **não são apagadas**: são parte do resultado.

---

## Encontro 1 — Confronto com o problema

| FATOS | HIPÓTESES | QUESTÕES DE APRENDIZAGEM | PLANO DE AÇÃO |
|:---|:---|:---|:---|
| O arquivo de maio de 2023 tem 4 partes; a parte 1 tem 1 milhão de viagens | A parte 1 é a primeira quinzena do mês[^1] | Como agrupar pontos geográficos sem distorcer a distância (graus de latitude e de longitude não têm o mesmo tamanho)? | Ingerir as partes e conferir hash e número de linhas |
| Cada viagem tem estação de início e de fim, com nome, código e coordenadas | O movimento se concentra em Manhattan abaixo do Central Park | Qual algoritmo de agrupamento serve para coordenadas: centroides, hierárquico ou densidade? | Montar o dicionário e rodar a análise exploratória |
| Há bicicletas clássicas e elétricas, e usuários membros e avulsos | O número de regiões operáveis fica entre 4 e 12 | Qual a unidade de análise certa: a viagem ou a estação? | Definir as regras de limpeza a partir dos achados |

**Socialização.** O objetivo é operacional (regiões de rebalanceamento), não acadêmico: o número
de regiões precisa caber na frota, e o resultado precisa dizer quanto do movimento cada região
concentra.

## Encontro 2 — Dados e unidade de análise

| FATOS | HIPÓTESES | QUESTÕES DE APRENDIZAGEM | PLANO DE AÇÃO |
|:---|:---|:---|:---|
| Na parte 1, 24 estações têm zero destinos e centenas de origens; as partes se sobrepõem no tempo | As partes são cortadas pela estação de destino (confirmada: com as 4 partes, origens ≈ destinos por estação) | Como conferir que a integração não perdeu nem duplicou viagens? | Integrar as 4 partes no notebook 02, conferindo contra o manifesto |
| ~1.850 estações respondem por todas as viagens; 0,24% das viagens não têm estação | Agregar por estação preserva a pergunta e torna o agrupamento viável | Como projetar latitude e longitude em quilômetros? | Agregar origens e destinos por estação no notebook 03 |
| Há viagens de segundos e de semanas, e um destino na coordenada (0, 0) | Viagens de menos de 1 minuto são desistências, não deslocamentos | O movimento deve entrar na distância? | Converter coordenadas em x e y em km, com a mesma escala nos dois eixos |
| "Morgan" aparece em estações de oficina **e** em estações públicas da Morgan Ave | Remover por padrão de texto apaga estações reais (confirmada) | — | Lista explícita de estações operacionais em `src/config.py` |

**Socialização.** Decidido que o movimento **não entra na distância**: entram só as coordenadas
(x, y em km). Origens, destinos e saldo descrevem e ordenam as regiões, e o critério "o
movimento distingue as regiões" vira um teste honesto, não circular.

## Encontro 3 — Modelagem e avaliação

| FATOS | HIPÓTESES | QUESTÕES DE APRENDIZAGEM | PLANO DE AÇÃO |
|:---|:---|:---|:---|
| 95 configurações testadas; 71 passam a regra de admissão; DBSCAN e HDBSCAN nenhuma | Densidade não serve: a rede é quase contínua (confirmada) | Silhueta e cotovelo concordam? | Escolher pela silhueta e conferir pelo cotovelo (04-1) |
| K-Means com 5 regiões, silhueta 0,441; cotovelo plano entre 5 e 7 | A região A concentra mais da metade do movimento (confirmada: 51,9%) | Como medir se uma estação nova cai na região certa? | Classificador de vizinhos com validação cruzada (05) |
| Nenhuma região passa de 2% de saldo no mês | O desequilíbrio está entre regiões[^2] | O saldo mensal mostra o desequilíbrio do pico? | Registrar o saldo por faixa horária como próxima etapa |

**Socialização.** Todos os critérios críticos atendidos: decisão de implantar as regiões como
regiões de **planejamento**. As regiões A e B atravessam o East River — limitação registrada.

## Encontro 4 — Implantação

| FATOS | HIPÓTESES | QUESTÕES DE APRENDIZAGEM | PLANO DE AÇÃO |
|:---|:---|:---|:---|
| O classificador concorda com o K-Means em 99,5% das estações; 2,6% ficam na fronteira | Uma estação nova longe da rede deve ser marcada, e não só classificada | Como saber se as regiões continuam valendo no mês seguinte? | Linha de base + PSI mensal (06) e aplicação Streamlit |
| PSI entre as quinzenas de maio = 0,0005 | A divisão do movimento entre regiões é estável no mês (confirmada) | — | Relatório final e retrospectiva |

[^1]: Refutada no Encontro 2: as partes se sobrepõem no tempo e são cortadas pela estação de
    destino. Analisar só a parte 1 daria saldo falso por estação.
[^2]: Refutada no Encontro 3: todas as regiões ficam com saldo abaixo de 0,5% do movimento no
    mês; o desequilíbrio relevante é o da hora do pico.
