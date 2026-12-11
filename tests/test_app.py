"""A aplicação Streamlit abre sem erro e classifica a posição padrão (Times Square)."""

import pytest

from src.config import MODELO_CLASSIFICADOR


@pytest.mark.skipif(not MODELO_CLASSIFICADOR.exists(), reason="rode os notebooks 00 a 06 antes")
def test_app_abre_sem_erro():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("src/deployment/app.py", default_timeout=60).run()
    assert not app.exception
    assert app.title[0].value == "Regiões de maior movimentação do Citi Bike"
    regiao = [m.value for m in app.markdown if "Esta posição pertence à" in m.value]
    assert regiao and "Região A — Midtown" in regiao[0]
    assert app.metric[0].value == "5 de 5"
    assert app.success[0].value.startswith("**O que fazer:**")
