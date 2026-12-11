# Regiões de maior movimentação do Citi Bike

## Introdução

O Citi Bike, sistema de bicicletas compartilhadas de Nova York, tem cerca de 1.850 estações
em Manhattan, Brooklyn, Queens e Bronx. A operação decide **onde reabastecer e recolher
bicicletas** (o *rebalanceamento*), onde ampliar docas e onde abrir estações novas — e não faz
isso estação por estação: as rotas dos caminhões e as metas são definidas por **região**.

Hoje as regiões operacionais seguem recortes administrativos (bairros, *boroughs*) que não
refletem onde as viagens de fato começam e terminam. Este projeto redesenha essas regiões **a
partir dos dados**: agrupa as estações pela posição geográfica e mostra quanto do movimento
cada região concentra, para que caminhões, equipes e docas sejam alocados pela demanda.

**Resultado em uma frase:** cinco regiões; a região A (Midtown, Downtown e Williamsburg)
reúne **22,5% das estações e 51,9% de todas as origens e destinos** de maio de 2023 — 7,6
vezes o movimento por estação da região do norte de Manhattan e do Bronx.

![Regiões e movimento por estação](imagens/modelagem/mapa-regioes.png)

## Dados do projeto

Viagens de **maio de 2023** do [Citi Bike System Data](https://citibikenyc.com/system-data):
3.453.144 viagens em quatro arquivos CSV (~675 MB), com estação, coordenadas, horário, tipo
de bicicleta e tipo de usuário. A base é pública e não traz dado pessoal. Detalhes em
[Fonte dos dados](fonte-dados.md) e [Entendimento dos dados](entendimento-dados.md).

### Levantamento inicial

!!! info "Tipo do projeto"
    - [x] Análise exploratória
    - [ ] Modelo preditivo
    - [x] Modelo de classificação
    - [x] Modelo de agrupamento
    - [ ] Detecção de anomalias

### Nível de acesso

!!! warning "Confidencialidade"
    - [x] Público
    - [ ] Interno (toda a organização)
    - [ ] Restrito (apenas a área requisitante)

### Objetivos de negócio

!!! quote ""
    1. Identificar as **regiões de maior concentração** de origens e destinos de viagens, para
       dimensionar caminhões, equipes e docas por região.
    2. Mostrar o **saldo de bicicletas** (saídas − chegadas) de cada região, para decidir de
       onde retirar e onde repor bicicletas.
    3. **Classificar uma estação nova** numa região existente, para que o planejamento a inclua
       na rota certa.

    O detalhamento está em [Critérios de sucesso](criterios-sucesso.md) e no
    [Canvas do Problema](pbl/canvas-do-problema.md).

## Sobre o projeto

### Histórico do documento

| Data       | Versão | Descrição                                                        | Autor        |
| :--------- | :----- | :--------------------------------------------------------------- | :----------- |
| 27/11/2026 | 1.0    | Versão inicial: Canvas, critérios e entendimento dos dados       | José Ricardo e Gustavo |
| 27/11/2026 | 1.1    | Base trocada para as 4 partes do mês (achado da EDA)             | José Ricardo e Gustavo |
| 07/12/2026 | 2.0    | Preparação, modelagem, avaliação, implantação e relatório final | Equipe |

### Dados do solicitante

``` mermaid
flowchart TD
    id1[Operação do sistema de bicicletas] --o id2[Rebalanceamento]
    id1 --o id3[Planejamento da rede]
```

| Nome                           | Cargo / Função                                   | E-mail |
| :----------------------------- | :----------------------------------------------- | :----- |
| Gerente de operações           | Dimensiona caminhões, equipes e docas por região | —      |
| Coordenador de rebalanceamento | Define de onde retirar e onde repor bicicletas   | —      |
| Equipe de planejamento da rede | Decide onde abrir estações novas                 | —      |

Os solicitantes são papéis, e não pessoas: o projeto usa dados abertos, sem cliente interno.

### Dados da equipe técnica

| Nome | Matrícula | Cargo / Função | E-mail |
|:---|:-:|:---|:---|
| José Ricardo Teixera Lages Sampaio | 2651200 | Exploração e tratamento dos dados (entendimento e preparação) | josericardo.barras18@gmail.com |
| Gustavo de Oliveira Rocha | 2650874 | Exploração e tratamento dos dados (entendimento e preparação) | gustavorocha@edu.unifor.br |
| Dalton Linconl Saraiva Damasceno Lima | 2650529 | Treinamento e avaliação do modelo (modelagem e avaliação) | daltonlinconl19@hotmail.com |
| Pablo Magalhães Holanda | 2650484 | Implantação (aplicação, monitoramento e manutenção) | pablomagalhes@gmail.com |
