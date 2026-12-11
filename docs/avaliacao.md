# Avaliação dos resultados

Enquanto a avaliação feita em [Modelagem dos dados](modelagem.md) é **técnica**, esta página
olha para o **projeto como um todo**: os resultados atendem aos objetivos de negócio, o
processo foi conduzido corretamente, e o que fazer em seguida. A apuração está em
`notebooks/05-avaliacao.ipynb`, e o resumo em `reports/05-avaliacao.json`.

## Confronto com os critérios de aceite

| Objetivo | Critério de aceite | Situação | Evidência |
|:-:|:---|:---|:---|
| 1 | 4 a 12 regiões (crítico) | atendido — 5 | `models/selecionado.json` |
| 1 | menor região ≥ 3% das estações (crítico) | atendido — 17,4% | `reports/tables/avaliacao/perfil.csv` |
| 1 | o movimento distingue as regiões: razão ≥ 1,3 e p < 0,05 (crítico) | atendido — razão 7,57; Kruskal-Wallis p ≈ 1e-172 | `docs/imagens/avaliacao/movimento-por-regiao.png` |
| 1 | regiões prioritárias com ≤ 30% das estações concentram ≥ 40% do movimento (crítico) | atendido — região A: 22,5% das estações, 51,9% do movimento | `reports/tables/avaliacao/criterios.csv` |
| 1 | silhueta ≥ 0,25 (não crítico) | atendido — 0,441 | `reports/tables/modelagem/varredura.csv` |
| 2 | saldo calculado para todas as regiões | atendido — 5 de 5 | `reports/tables/avaliacao/saldo.csv` |
| 2 | regiões com saldo > 2% apontadas como doadoras/receptoras | atendido — nenhuma acima do limite (ver ressalva) | `reports/tables/avaliacao/saldo.csv` |
| 3 | estação nova na região certa em ≥ 85% dos casos (crítico) | atendido — 98,1% (validação cruzada, 5 dobras) | notebook 05 |
| 3 | ≥ 95% das estações com região | atendido — 100% | notebook 05 |

**Leitura consolidada.** Os **9 critérios foram atendidos**, os 5 críticos entre eles. Para o
negócio: as regiões desenhadas só pela geografia separam de fato onde o sistema é usado — a
região A, com um quinto das estações, concentra metade das origens e destinos e tem 7,6 vezes
o movimento por estação da região E. Isso justifica alocar caminhões, equipes e docas pela
demanda de cada região. As regiões também são **estáveis** (índice de Rand ajustado de 0,98
em 20 reamostras de 80% das estações) e uma estação nova cai na região certa em 98% dos casos.

**Ressalva ao objetivo 2.** O critério foi atendido como foi escrito, mas o resultado mostra
que o saldo **mensal** não serve para a decisão que motivou o projeto: no mês, quase tudo o que
sai de uma região volta a ela (o maior saldo, o da região C, é 0,4% do movimento). O
desequilíbrio que esvazia estações é o da hora do pico, que o saldo do mês cancela. O que a
análise mostrou de útil: o desequilíbrio entre estações é **interno** a cada região (em A e B
é 13 e 30 vezes o saldo da região), então a rota de uma região recolhe e repõe sem cruzar para
outra.

![Movimento por estação em cada região](imagens/avaliacao/movimento-por-regiao.png)

**Pergunta SMART 3 (perfil).** O tipo de bicicleta muda entre as regiões (V de Cramér 0,23):
na região E (norte de Manhattan e Bronx) 76% das viagens são em elétrica, contra 33% em A. O
tipo de usuário muda pouco (V = 0,06): o avulso vai de 13% (E) a 25% (D).

**Impacto operacional e financeiro.** Sem o custo por rota e o valor da viagem perdida (pendência
de dados), o impacto é estimado em unidades operacionais: uma frota de 10 caminhões alocada
pela demanda poria ~5 na região A e menos de 1 em D e E, contra 2 por região numa divisão por
igual. Financeiramente, uma rota se paga se evitar `custo da rota / valor por viagem` viagens
perdidas no mês — a conta fica pronta para a operação preencher.

### Critérios não atendidos

Nenhum critério ficou sem atender. O ponto em aberto é de **escopo**, não de resultado:

| Critério | Causa | Natureza |
|:---|:---|:---|
| Saldo no horário de pico (não era critério; é a dor do Canvas) | o objetivo 2 foi definido sobre o mês | mudança de escopo para a próxima iteração |

Destrava com: recalcular o saldo por faixa horária (os dados já têm o horário) — depende só da
equipe de dados.

## Revisão do processo

- **O que funcionou** — declarar a regra de admissão e as metas **antes** de olhar o resultado;
  deixar o movimento fora da distância para que o teste de negócio fosse honesto; gravar
  figura e tabela-fonte juntas; conferir cada etapa com `assert` (total de linhas, somas,
  erro da projeção).
- **O que atrasou** — a partição dos arquivos: a primeira leitura (a parte 1 seria a primeira
  quinzena) estava errada e só apareceu quando origens e destinos por estação foram cruzados.
  A base foi trocada para as quatro partes e as fases 2 e 3 refeitas.
- **O que foi esquecido** — uma regra por padrão de texto ("Morgan") quase removeu quatro
  estações públicas; foi corrigida para uma lista explícita. Ação registrada: toda regra de
  remoção imprime os nomes que remove.

Lacunas que ficam como limitação:

1. **Regiões atravessam o East River** — A inclui ~40 estações de Williamsburg e Greenpoint; B
   junta o Upper East/West Side com Long Island City e Astoria. A distância é em linha reta,
   não de rua.
2. **Saldo mensal** — ver ressalva acima.
3. **Jersey City e Hoboken fora** — as origens estão em outro arquivo.
4. **Um só mês** — maio; o monitoramento mensal existe para isso.

??? note "Perguntas que ajudam nesta revisão"
    - alguma conclusão está apoiada em dado que não foi conferido? **Não**: total de viagens,
      somas por estação e projeção têm `assert`.
    - as decisões metodológicas relevantes ficaram registradas? **Sim**: nos notebooks e em
      [Análise exploratória](analise-exploratoria.md#escolhas-metodologicas).
    - alguém que não participou consegue reproduzir? **Sim**: `uv sync`, `uv run invoke
      ingestao` e `uv run invoke notebooks`.
    - o tratamento de dados pessoais foi adequado? A base não tem dado pessoal.

## Próximas etapas

!!! info "Decisão"
    - [x] **Implantar** — seguir para [Implantação](implantacao.md), com as regiões como
      regiões de **planejamento** (alocação mensal de caminhões, equipes e docas)
    - [ ] **Iterar** — voltar a uma fase anterior; indique qual e por quê
    - [ ] **Encerrar** — registrar o aprendizado e não prosseguir

Todos os critérios críticos foram atendidos. As lacunas 1 e 2 limitam o uso para
roteirização diária, não a alocação mensal — por isso viram iterações em paralelo:

| Ação | Responsável | Prazo |
|:---|:---|:---|
| Publicar as regiões, o classificador e a aplicação | equipe de dados | imediato |
| Saldo por faixa horária (pico da manhã e da tarde) | equipe de dados | próxima iteração |
| Distância de rua, ou impedir regiões que cruzem rios | equipe de dados + operações | próxima iteração |
| Incluir as viagens de Jersey City | equipe de dados | próxima iteração |
| Obter custo por rota e valor da viagem perdida | operações / financeiro | antes da próxima avaliação |
| Comparar cada mês novo com a linha de base (PSI) | equipe de dados | mensal |
