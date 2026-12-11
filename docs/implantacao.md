# Implantação

Um resultado só é útil quando quem decide consegue acessá-lo. Esta página descreve **como a
entrega chega ao usuário**, como ela é mantida em funcionamento e como o projeto é encerrado.

## Plano de implantação

A entrega tem duas formas, porque há dois consumidores com perguntas diferentes:

- a **operação** quer o retrato do mês — que região concentra o movimento, com quantas
  estações e que perfil — para alocar caminhões, equipes e docas;
- o **planejamento** quer uma resposta pontual — em que região cai uma estação nova.

Uma **aplicação Streamlit** (`src/deployment/app.py`) atende às duas: a aba "Regiões" mostra o
mapa e o perfil; a aba "Classificar uma estação nova" recebe latitude e longitude e devolve a
região, a confiança e a situação (ok, fronteira, longe da rede ou fora da área); a aba
"Analisar uma base nova" recebe os arquivos de viagens de outro período e diz em que região
cai cada estação. A tabela de estações com região vai em CSV para quem monta as rotas.

| Entrega | Consumidor | Meio | Frequência |
|:---|:---|:---|:---|
| Mapa e perfil das regiões | gerente de operações | aplicação Streamlit e este site | mensal |
| Região de uma estação nova | planejamento da rede | aplicação Streamlit (formulário) | sob demanda |
| Estações com região | coordenador de rebalanceamento | `data/processed/estacoes_regioes.csv` | mensal |
| Relatório de monitoramento | equipe de dados | notebook 06, seção 6 | mensal |
| Regiões de uma base nova (outro mês) | operação e equipe de dados | aplicação Streamlit (upload de CSV ou ZIP) | sob demanda |

```mermaid
flowchart LR
    A["mês novo no S3<br/>Citi Bike System Data"] --> B["invoke ingestao<br/>+ invoke notebooks"]
    B --> C["regiões, classificador,<br/>linha de base, PSI"]
    C --> D["aplicação Streamlit<br/>operação e planejamento"]
```

A atualização é disparada **manualmente uma vez por mês**, quando o Citi Bike publica o mês
anterior: `uv run invoke ingestao` (com as constantes do mês novo em `src/config.py`) e
`uv run invoke notebooks`. A aplicação roda com `uv run invoke app` e lê só os arquivos que o
pipeline gravou — não há passo manual entre o notebook e o que o usuário vê.

### Analisar uma base nova

A aba **"Analisar uma base nova"** recebe uma base de viagens com a **mesma estrutura** da de
treino (as colunas do Citi Bike System Data a partir de 2021), em CSV ou no ZIP do mês, e faz
num só passo o caminho dos notebooks 02, 03 e 06 (`src/model/base_nova.py`):

1. **limpeza** com as mesmas regras do notebook 02 (o período é o mês em que começa a maior
   parte das viagens);
2. **agregação por estação** e regras 8 e 9 do notebook 03;
3. **classificação** de cada estação pelo classificador de 5 vizinhos, com confiança e
   situação, como na aba de estação nova;
4. **comparação com a linha de base** de maio de 2023: PSI do movimento entre regiões e % de
   estações novas, com os mesmos gatilhos de retreino da seção de monitoramento.

O modelo **não** é retreinado: a base nova é lida através das regiões que já existem. O
resultado aparece em métricas, mapa, perfil por região (ao lado do % de maio), uma lista das
estações que pedem atenção (novas, na fronteira ou longe da rede) e um botão para baixar as
estações com região em CSV.

Se faltarem partes do mês, a aplicação avisa: o Citi Bike divide o mês pela estação de destino,
e uma parte sozinha deixa estações com saídas e sem chegadas (1,3% delas só com a parte 1 de
maio). Com os quatro arquivos de maio, a função reproduz exatamente a base de estações do
notebook 03 (mesmas 1.823 estações, origens, destinos e saldo) e PSI ≈ 0.

**Como uma estação nova é classificada** (`src/model/regioes.py`):

1. fora da área de operação (lat 40,4–41,0; lng −74,3 a −73,6) → recusada;
2. a posição é projetada em km, como no treino;
3. os 5 vizinhos mais próximos votam; confiança = fração dos votos na região vencedora;
4. confiança < 80% → **fronteira** (2,6% das estações atuais estão nela);
5. estação existente mais próxima a mais de 2 km → **região indicativa** (longe da rede).

![Fronteira entre regiões](imagens/implantacao/fronteira.png)

## Monitoramento e manutenção

A cada mês novo, a seção 6 do notebook 06 compara o mês com a linha de base de maio de 2023
(`models/linha_de_base.json`).

| O que monitorar | Como | Periodicidade | Ação se desviar |
|:---|:---|:---|:---|
| Execução da carga | `invoke ingestao` termina sem erro e grava o manifesto | mensal | conferir se o Citi Bike mudou o formato ou o endereço |
| Volumetria | viagens do mês contra o mesmo mês do ano anterior e o anterior | mensal | queda > 30% sem explicação sazonal = falha de origem |
| Qualidade | % de viagens sem estação (0,24% em maio) e estações novas | mensal | acima de 1%: revisar as regras do notebook 02 |
| Desvio de distribuição | **PSI** do movimento entre regiões contra a linha de base | mensal | ≥ 0,10 atenção; ≥ 0,25 reavaliar as regiões |
| Desempenho do classificador | acurácia em validação cruzada nas estações do mês | mensal | abaixo de 85% (critério crítico): retreinar |
| Rede | estações novas (fora da lista da linha de base) e estações sem região | mensal | > 5% de estações novas: retreinar |

O limiar do PSI foi calibrado com dado real: entre as duas quinzenas de maio o PSI é **0,0005**
— muito abaixo de 0,10. Um mês que passe de 0,10 indica mudança real (inverno, expansão da
rede, obra), e não ruído.

Quando algo falha, a **equipe de dados** é acionada; enquanto o problema não é resolvido, a
aplicação continua mostrando o **último mês válido** (os arquivos só são substituídos quando
o pipeline termina sem erro) e a operação mantém as regiões vigentes.

### Retreinamento

O modelo é retreinado (notebooks 03 a 06) quando **qualquer** gatilho dispara:

- PSI ≥ 0,25 no movimento entre regiões;
- mais de 5% das estações do mês não existiam na linha de base;
- acurácia do classificador abaixo de 85%;
- calendário: ao menos uma vez por estação do ano (o padrão de inverno é diferente).

Para reproduzir o treino basta `uv sync` e `uv run invoke notebooks --de 03-preparacao`: a
semente (42) e todos os parâmetros estão em `src/config.py`, e o notebook 04-0 confere que o
ajuste é reprodutível.

## Relatório final

| Artefato | Local |
|:---|:---|
| Relatório final | [`docs/relatorio-final.md`](relatorio-final.md) |
| Avaliação em JSON | `reports/05-avaliacao.json` |
| Apresentação | `docs/apresentacoes/` (a preparar para a banca) |

## Revisão do projeto

- **O que deu certo** — o Canvas com metas numéricas antes da modelagem tornou a avaliação
  objetiva; a regra de admissão declarada antes evitou escolher o algoritmo pelo resultado;
  conferir cada etapa com `assert` pegou a partição dos arquivos e a regra do "Morgan".
- **O que poderia ter sido melhor** — a primeira hipótese sobre a base (parte 1 = primeira
  quinzena) foi aceita sem conferir; o cruzamento de origens e destinos por estação deveria
  ser o primeiro passo de qualquer análise de fluxo.
- **O que fazer diferente** — escrever o objetivo de saldo já no grão de tempo da decisão (a
  hora do pico), e não no grão mais fácil de calcular (o mês); listar remoções por nome, nunca
  por padrão de texto.

Após o encerramento: a **equipe de dados** mantém o pipeline mensal e o monitoramento; os dados
são públicos (sem controle de acesso); o ponto de contato é Pablo Magalhães Holanda, responsável pela implantação.
