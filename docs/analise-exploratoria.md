# Análise exploratória

Esta página resume **o desenho** da análise exploratória: quais notebooks existem, o que cada
um responde e as decisões metodológicas que valem para todos. Os resultados ficam nas figuras
de `docs/imagens/eda/` e nas tabelas de `reports/tables/eda/`.

## Mapa dos notebooks

| Notebook | Objetivo | Recorte | Saída principal |
|:---|:-:|:---|:---|
| `00-dicionario-dados.ipynb` | todos | as 4 partes de maio, 17 colunas (13 + 4 derivadas) | `data/processed/dicionario.csv`, `references/dicionario-de-dados.md` |
| `01-analise-exploratoria.ipynb` | 1, 2 | as 4 partes de maio, base bruta | 14 figuras e 15 tabelas em `docs/imagens/eda/` e `reports/tables/eda/` |

A coluna **Objetivo** referencia a numeração dos [critérios de sucesso](criterios-sucesso.md).
A EDA alimenta os três objetivos ao mesmo tempo (é uma base só, com um grão só); por isso um
único notebook, organizado pelas etapas do roteiro da disciplina.

## Desenho da EDA

O notebook 01 lê o dicionário e percorre as colunas **pelo tipo** (nominal, contínua,
discreta, temporal), na ordem do roteiro:

| Seção | Técnica | O que responde |
|:---|:---|:---|
| Análises iniciais | volume, tipos, unicidade do `ride_id`, período; **partição dos arquivos** | os dados representam o mês? |
| Univariada | frequências (nominais), histograma + boxplot em log + assimetria e curtose (contínuas), barras (discretas), série diária (temporal), curva de concentração por estação | como cada variável se distribui? |
| Bivariada | boxplot e mediana por grupo + Mann-Whitney (nominal × contínua), V de Cramér (nominal × nominal), % de cada grupo por hora e dia (nominal × tempo) | quais variáveis andam juntas? |
| Multivariada | mapa das estações com movimento e saldo; origens × destinos por estação | que estrutura espacial existe? |
| Valores ausentes | contagem por coluna e perfil das viagens sem estação | a ausência é aleatória ou estrutural? |
| Outliers | regra do IQR comparada com regras de domínio (1 min, 24 h, área de operação, oficina) | há valor implausível? |
| Correlação | Spearman (amostra de 300 mil viagens) e pares com \|ρ\| ≥ 0,6 | há redundância? |
| Seleção | tabela de decisão por coluna | o que segue para a preparação? |

![](imagens/eda-steps.png)

Principais figuras:

![Partição dos arquivos](imagens/eda/particao-origens-destinos.png)

![Mapa das estações](imagens/eda/multivariada-mapa-estacoes.png)

![Concentração do movimento](imagens/eda/univariada-concentracao-estacoes.png)

### Escolhas metodológicas

- **Ler as quatro partes juntas** — cada parte é cortada pela estação de destino; uma parte
  sozinha mostra estações sem nenhuma chegada e um saldo falso.
- **Mediana, e não média** — duração e distância têm cauda longa legítima (passeios) e
  ilegítima (bicicletas não devolvidas); a média de duração (17 min) é quase o dobro da
  mediana (10 min).
- **Limites de domínio, e não o IQR, para outliers** — o IQR cortaria ~6% das viagens, quase
  todas passeios reais de 40 a 80 minutos; o negócio define o que não é deslocamento
  (menos de 1 min, mais de 24 h).
- **Percentual de cada grupo, e não volume, ao comparar membros e avulsos** — os membros são
  4 vezes mais numerosos e dominariam qualquer contagem absoluta.
- **Média por dia, e não contagem, por dia da semana** — maio de 2023 tem cinco segundas,
  terças e quartas e só quatro dos outros dias.
- **Mapa com correção de aspecto** — um grau de longitude mede ~84 km e um de latitude ~111
  km em Nova York; sem correção, o mapa (e qualquer distância) fica achatado.
- **Amostragem só no que tem custo quadrático ou é visual** — correlação e boxplots usam uma
  amostra aleatória (semente 42); contagens, medianas e testes usam a base inteira.
- **O movimento não entra na distância do agrupamento** — só descreve as regiões; senão o
  teste "o movimento distingue as regiões" seria circular.

## Reprodução

```bash
uv run invoke notebooks                          # executa 00 a 06 em ordem
uv run invoke notebooks --de 01-analise-exploratoria
```

Os notebooks são versionados **sem saída** (o hook `nbstripout` do pre-commit limpa as
células). Por isso toda figura é gravada em `docs/imagens/<fase>/` e toda tabela em
`reports/tables/<fase>/` no momento em que é produzida.

## Dados por trás de cada gráfico

A função `salvar_figura` (`src/utils/io.py`) grava a figura em PNG e, na mesma chamada, a
tabela que a originou em `reports/tables/<fase>/<mesmo nome>.csv`, com **separador `;` e
vírgula decimal** (abre direto no Excel em português). Assim o dado não tem como divergir do
gráfico.
