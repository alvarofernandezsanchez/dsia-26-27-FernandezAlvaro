from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def crear_app():
    return AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()


def test_inicio():
    app = crear_app()

    assert not app.exception
    assert not app.error
    assert app.header[0].value == "Market Overview"
    assert len(app.metric) == 8
    assert len(app.dataframe) == 1


def test_analisis_historico():
    app = crear_app()

    app.sidebar.radio[0].set_value("Análisis de divisas").run()

    assert not app.exception
    assert not app.error
    assert app.header[0].value == "Market Analytics"
    assert len(app.metric) == 4
    assert len(app.dataframe) == 1


def test_pagina_predicciones():
    app = crear_app()

    app.sidebar.radio[0].set_value("Predicciones").run()

    assert not app.exception
    assert not app.error
    assert app.header[0].value == "ML Forecast"
    assert app.button[0].label == (
        "Actualizar mercado y generar predicciones"
    )
    assert len(app.metric) == 7


def test_informe_mock():
    app = crear_app()

    app.sidebar.radio[0].set_value("Informe IA").run()

    app.button[0].click().run()

    assert not app.exception
    assert not app.error
    assert "research_result" in app.session_state

    resultado = app.session_state["research_result"]

    assert resultado["proveedor"] == "mock"
    assert resultado["informe"].strip()
    assert resultado["registros"] > 0
    assert resultado["duracion"] >= 0


def test_system_health():
    app = crear_app()

    app.sidebar.radio[0].set_value("System Health").run()

    assert not app.exception
    assert not app.error
    assert app.header[0].value == "System Health"

    metricas = {
        metrica.label: metrica.value
        for metrica in app.metric
    }

    assert metricas["Aplicación"] == "Online"
    assert metricas["Dataset"] == "Disponible"
    assert metricas["Modelo ML"] == "Disponible"
    assert int(metricas["Valores nulos"]) == 0
    assert int(metricas["Duplicados"]) == 0


def test_ia_real_sin_password(monkeypatch):
    monkeypatch.setenv("AI_ACCESS_PASSWORD", "test-password")

    app = crear_app()

    app.sidebar.radio[0].set_value("Informe IA").run()
    selector = next(
        radio for radio in app.radio
        if radio.label == "Modo de ejecución"
    )

    selector.set_value("real").run()

    assert not app.exception
    assert any(
        "acceso autorizado" in aviso.value
        for aviso in app.warning
    )
    assert len(app.button) == 0


def test_ia_real_password_incorrecta(monkeypatch):
    monkeypatch.setenv("AI_ACCESS_PASSWORD", "test-password")

    app = crear_app()

    app.sidebar.radio[0].set_value("Informe IA").run()
    selector = next(
        radio for radio in app.radio
        if radio.label == "Modo de ejecución"
    )

    selector.set_value("real").run()
    app.text_input[0].set_value("incorrecta").run()

    assert not app.exception
    assert any(
        "acceso autorizado" in aviso.value
        for aviso in app.warning
    )
    assert len(app.button) == 0


def test_ia_real_password_correcta(monkeypatch):
    monkeypatch.setenv("AI_ACCESS_PASSWORD", "test-password")

    app = crear_app()

    app.sidebar.radio[0].set_value("Informe IA").run()
    selector = next(
        radio for radio in app.radio
        if radio.label == "Modo de ejecución"
    )

    selector.set_value("real").run()
    app.text_input[0].set_value("test-password").run()

    assert not app.exception
    assert not app.error
    assert app.button[0].label == (
        "Generar informe de inteligencia financiera"
    )