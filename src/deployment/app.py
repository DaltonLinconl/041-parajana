"""Aplicação Streamlit: regiões de maior movimentação do Citi Bike.

Execute com `uv run invoke app` ou `uv run streamlit run src/deployment/app.py`.
Lê só o que o pipeline gravou (data/processed, models e reports): rodar os notebooks de 00 a
06 antes.
"""

import json

import pandas as pd
import streamlit as st

from src.config import CSV_DECIMAL, CSV_SEP, ESTACOES_REGIOES, LINHA_DE_BASE, REPORTS
from src.model.base_nova import BaseInvalida, processar
from src.model.geo import projetar_km
from src.model.regioes import (
    CONFIANCA_FRONTEIRA,
    DISTANCIA_MAXIMA_KM,
    VIZINHOS,
    carregar,
    classificar,
)

CORES = {"A": "#1f77b4", "B": "#ff7f0e", "C": "#2ca02c", "D": "#d62728", "E": "#9467bd"}

#: Situação devolvida por `classificar` → (rótulo curto, cor, o que significa, o que fazer).
SITUACOES = {
    "ok": (
        "Dentro da região",
        "#1e8e3e",
        "A posição fica claramente dentro de uma região: as estações vizinhas concordam.",
        "Pode incluir a estação na rota e nas metas desta região.",
    ),
    "fronteira entre regiões": (
        "Na fronteira",
        "#b06000",
        "A posição fica entre duas regiões: as estações vizinhas se dividem.",
        "A operação decide em qual rota ela entra (a região mostrada é a da maioria).",
    ),
    "longe da rede atual: região indicativa": (
        "Longe da rede",
        "#c26401",
        f"Não existe nenhuma estação a menos de {DISTANCIA_MAXIMA_KM:.0f} km desta posição.",
        "A região é só uma indicação: confirme com o planejamento antes de usar.",
    ),
    "fora da área de operação": (
        "Fora da área",
        "#c5221f",
        "A posição está fora da área de operação do Citi Bike (Nova York e Jersey City).",
        "Confira se latitude e longitude não estão trocadas ou com o sinal errado.",
    ),
}

_MINIMO = round(CONFIANCA_FRONTEIRA * VIZINHOS)
_KM = f"{DISTANCIA_MAXIMA_KM:.0f} km"
LEGENDA = f"""
**Como a região é decidida.** O aplicativo procura as **{VIZINHOS} estações existentes mais
próximas** da posição informada (os *vizinhos*) e vê a que região cada uma pertence. A região
escolhida é a da maioria.

| Termo | O que quer dizer |
|:---|:---|
| **Vizinhos na mesma região** | das {VIZINHOS} estações mais próximas, quantas são da região |
| **Estação mais próxima** | distância em linha reta até a estação existente mais perto |
| **Situação** | o resumo das duas medidas acima, com a recomendação de uso |

| Situação | Quando acontece | O que fazer |
|:---|:---|:---|
| **Dentro da região** | {_MINIMO} ou mais vizinhos na mesma região | usar a região |
| **Na fronteira** | menos de {_MINIMO} vizinhos na mesma região | a operação escolhe a rota |
| **Longe da rede** | nenhuma estação a menos de {_KM} | região só como indicação |
| **Fora da área** | fora de Nova York e Jersey City | conferir as coordenadas |
"""


def _etiqueta(texto: str, cor: str, tamanho: str = "0.95rem") -> str:
    return (
        f'<span style="background:{cor};color:white;padding:0.2rem 0.7rem;border-radius:1rem;'
        f'font-weight:600;font-size:{tamanho};white-space:nowrap">{texto}</span>'
    )


def aba_estacao_nova(classificador, nomes, estacoes: pd.DataFrame) -> None:
    st.write(
        "Informe a posição de uma estação (nova ou existente) para saber em que região ela cai. "
        "Dica: no Google Maps, clique com o botão direito no local e copie os números."
    )
    c1, c2 = st.columns(2)
    lat = c1.number_input("Latitude", value=40.7580, format="%.5f", help="ex.: 40.75800")
    lng = c2.number_input("Longitude", value=-73.9855, format="%.5f", help="ex.: -73.98550")
    r = classificar(lat, lng, classificador, nomes)
    rotulo, cor_situacao, significado, acao = SITUACOES[r.situacao]

    with st.container(border=True):
        if r.regiao is None:
            st.markdown(_etiqueta(rotulo, cor_situacao), unsafe_allow_html=True)
            st.error(f"{significado} {acao}")
        else:
            st.markdown(
                f'<div style="color:#6b7280;font-size:0.9rem">Esta posição pertence à</div>'
                f'<div style="display:flex;align-items:center;gap:0.8rem;margin:0.3rem 0 0.8rem">'
                f'<span style="background:{CORES.get(r.regiao, "#555")};color:white;'
                f"width:3rem;height:3rem;border-radius:0.6rem;display:flex;align-items:center;"
                f'justify-content:center;font-size:1.8rem;font-weight:700">{r.regiao}</span>'
                f'<span style="font-size:1.6rem;font-weight:600">Região {r.regiao} — {r.nome}'
                f"</span></div>",
                unsafe_allow_html=True,
            )
            x, y = projetar_km([lat], [lng])
            dist = ((estacoes["x_km"] - x[0]) ** 2 + (estacoes["y_km"] - y[0]) ** 2) ** 0.5
            mais_proxima = estacoes.loc[dist.idxmin(), "estacao"]
            votos = round(r.confianca * VIZINHOS)

            m1, m2, m3 = st.columns(3)
            m1.metric(
                "Vizinhos na mesma região",
                f"{votos} de {VIZINHOS}",
                help=f"Das {VIZINHOS} estações existentes mais próximas, quantas são da região "
                "escolhida. Quanto mais, mais segura a resposta.",
            )
            m1.caption(f"{r.confianca:.0%} de concordância")
            m2.metric(
                "Estação mais próxima",
                f"{r.distancia_estacao_km:.2f} km".replace(".", ","),
                help="Distância em linha reta até a estação que já existe mais perto.",
            )
            if r.distancia_estacao_km < 0.03:
                m2.caption(f"{mais_proxima} (a posição já é esta estação)")
            else:
                m2.caption(mais_proxima)
            m3.markdown(
                '<div style="font-size:0.875rem;margin-bottom:0.45rem">Situação</div>'
                + _etiqueta(rotulo, cor_situacao, "1.1rem"),
                unsafe_allow_html=True,
            )
            m3.caption(significado)
            (st.success if r.situacao == "ok" else st.warning)(f"**O que fazer:** {acao}")

    if r.regiao is not None:
        raio = max(1.0, r.distancia_estacao_km + 0.5)
        perto = estacoes[dist <= raio]
        pontos = pd.concat(
            [
                perto.assign(cor=perto["regiao"].map(CORES), tamanho=25)[
                    ["lat", "lng", "cor", "tamanho"]
                ],
                pd.DataFrame({"lat": [lat], "lng": [lng], "cor": ["#000000"], "tamanho": [40]}),
            ]
        )
        st.map(
            pontos,
            latitude="lat",
            longitude="lng",
            color="cor",
            size="tamanho",
            zoom=14 if raio <= 1.0 else 11,
        )
        st.caption(
            "Ponto preto: a posição informada. Pontos coloridos: estações existentes num raio "
            f"de {raio:.0f} km, na cor da sua região."
        )

    with st.expander("Como ler o resultado"):
        st.markdown(LEGENDA)
        st.markdown(
            " ".join(f"{_etiqueta(letra, cor)} {nomes[letra]}<br>" for letra, cor in CORES.items()),
            unsafe_allow_html=True,
        )


@st.cache_data
def dados():
    estacoes = pd.read_csv(ESTACOES_REGIOES, sep=";")
    avaliacao = json.loads((REPORTS / "05-avaliacao.json").read_text(encoding="utf-8"))
    return estacoes, avaliacao


@st.cache_resource
def modelo():
    return carregar()


@st.cache_data
def linha_de_base():
    return json.loads(LINHA_DE_BASE.read_text(encoding="utf-8"))


def aba_base_nova(classificador, nomes) -> None:
    st.write(
        "Envie uma base de viagens com a **mesma estrutura** da usada no treino (Citi Bike "
        "System Data, formato de 2021 em diante): os CSV de um mês ou o ZIP do mês. A aplicação "
        "aplica as mesmas regras de limpeza, agrega por estação, coloca cada estação numa região "
        "e compara com a linha de base de maio de 2023. O modelo **não** é retreinado."
    )
    st.caption(
        "Envie **todas as partes** do mês: o Citi Bike divide o mês pela estação de destino, e "
        "uma parte sozinha dá saldo errado."
    )
    arquivos = st.file_uploader(
        "Arquivos CSV ou ZIP", type=["csv", "zip"], accept_multiple_files=True
    )
    if not arquivos:
        return
    chave = tuple((a.name, a.size) for a in arquivos)
    if st.button("Processar base", type="primary"):
        try:
            with st.spinner("Lendo, limpando e classificando as estações..."):
                st.session_state["base_nova"] = (
                    chave,
                    processar(arquivos, classificador, nomes, linha_de_base()),
                )
        except BaseInvalida as erro:
            st.session_state.pop("base_nova", None)
            st.error(f"Base inválida: {erro}")
            return
    guardado = st.session_state.get("base_nova")
    if not guardado or guardado[0] != chave:
        return
    r = guardado[1]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Período", r.periodo)
    c2.metric(
        "Viagens válidas",
        f"{r.viagens_validas:,}".replace(",", "."),
        f"{r.viagens_validas / r.viagens_lidas - 1:.2%} na limpeza",
        delta_color="off",
    )
    c3.metric(
        "Estações",
        f"{len(r.estacoes):,}".replace(",", "."),
        f"{r.pct_estacoes_novas:.1%} novas",
        delta_color="off",
    )
    c4.metric("PSI frente a maio/2023", f"{r.psi:.3f}", r.leitura_psi, delta_color="off")
    for alerta in r.alertas:
        st.warning(alerta)
    if not r.alertas:
        st.success(
            "Nenhum gatilho de retreino: as regiões atuais continuam valendo para esta base."
        )

    col_mapa, col_tabela = st.columns([3, 2])
    with col_mapa:
        pontos = r.estacoes.dropna(subset=["regiao"])
        pontos = pontos.assign(cor=pontos["regiao"].map(CORES))
        st.map(pontos, latitude="lat", longitude="lng", color="cor", size=40)
    with col_tabela:
        base = pd.Series(linha_de_base()["pct_movimento"])
        tabela = pd.DataFrame(
            {
                "região": r.perfil["nome"],
                "estações": r.perfil["estacoes"],
                "% do movimento": (r.perfil["pct_movimento"] * 100).round(1),
                "% em maio/2023": (base * 100).round(1),
                "movimento por estação": r.perfil["movimento_por_estacao"].round(0),
                "saldo (% do mov.)": (r.perfil["saldo_pct_movimento"] * 100).round(2),
            }
        )
        st.dataframe(tabela, width="stretch")

    atencao = r.estacoes[(r.estacoes["situacao"] != "ok") | r.estacoes["estacao_nova"]]
    st.subheader(f"Estações que pedem atenção ({len(atencao)})")
    st.caption(
        "Estações novas (não existiam em maio/2023), na fronteira entre regiões ou longe da rede."
    )
    st.dataframe(
        atencao[
            [
                "estacao",
                "regiao",
                "nome_regiao",
                "confianca",
                "distancia_estacao_km",
                "situacao",
                "estacao_nova",
                "movimento",
            ]
        ].round(2),
        width="stretch",
        hide_index=True,
    )
    with st.expander("Regras de limpeza aplicadas"):
        st.dataframe(
            r.limpeza.assign(pct_removido=(r.limpeza["pct_removido"] * 100).round(3)),
            width="stretch",
            hide_index=True,
        )

    colunas = [
        "estacao",
        "lat",
        "lng",
        "regiao",
        "nome_regiao",
        "confianca",
        "situacao",
        "estacao_nova",
        "origens",
        "destinos",
        "movimento",
        "saldo",
        "pct_membros",
        "pct_eletricas",
        "duracao_mediana_min",
    ]
    csv = r.estacoes[colunas].to_csv(index=False, sep=CSV_SEP, decimal=CSV_DECIMAL)
    st.download_button(
        "Baixar estações com região (CSV)",
        csv.encode("utf-8-sig"),
        file_name=f"estacoes_regioes_{r.periodo}.csv",
        mime="text/csv",
    )


def main() -> None:
    st.set_page_config(page_title="Regiões do Citi Bike", layout="wide")
    st.title("Regiões de maior movimentação do Citi Bike")
    estacoes, avaliacao = dados()
    classificador, nomes = modelo()
    st.caption(
        f"Maio de 2023 · {len(estacoes):,} estações · modelo "
        f"{avaliacao['modelo']['algoritmo']} ({avaliacao['modelo']['configuracao']})".replace(
            ",", "."
        )
    )

    aba_mapa, aba_nova, aba_base = st.tabs(
        ["Regiões", "Classificar uma estação nova", "Analisar uma base nova"]
    )

    with aba_mapa:
        col_mapa, col_tabela = st.columns([3, 2])
        with col_mapa:
            pontos = estacoes.assign(cor=estacoes["regiao"].map(CORES))
            st.map(pontos, latitude="lat", longitude="lng", color="cor", size=40)
        with col_tabela:
            perfil = pd.DataFrame(avaliacao["perfil"]).set_index("regiao")
            tabela = pd.DataFrame(
                {
                    "região": perfil["nome"],
                    "estações": perfil["estacoes"],
                    "% do movimento": (perfil["pct_movimento"] * 100).round(1),
                    "movimento por estação": perfil["movimento_por_estacao"].round(0),
                    "saldo (% do mov.)": (perfil["saldo_pct_movimento"] * 100).round(2),
                    "% elétricas": (perfil["pct_eletricas"] * 100).round(0),
                }
            )
            st.dataframe(tabela, width="stretch")
            p = avaliacao["prioritarias"]
            regioes = ", ".join(p["regioes"])
            st.info(
                f"Regiões prioritárias {regioes}: {p['pct_estacoes']:.0%} das estações "
                f"e {p['pct_movimento']:.0%} das origens e destinos."
            )

    with aba_nova:
        aba_estacao_nova(classificador, nomes, estacoes)

    with aba_base:
        aba_base_nova(classificador, nomes)


if __name__ == "__main__":
    main()
