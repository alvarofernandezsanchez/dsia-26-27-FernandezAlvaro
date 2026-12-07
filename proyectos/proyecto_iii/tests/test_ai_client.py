
import json
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest
from openai import OpenAIError

from divisas_app.ai_client import (
    AIClient,
    AIConfigurationError,
    AIInputError,
    AIProviderError,
    AIResponse,
    AIResponseError,
)
from divisas_app.config import AppConfig


@pytest.fixture
def metrics():
    """Devuelve estadísticas históricas de ejemplo."""
    return pd.DataFrame([
        {
            "base": "EUR",
            "quote": "USD",
            "mean_rate": 1.15,
            "variation_pct": 8.5,
        }
    ])


@pytest.fixture
def predictions():
    """Devuelve predicciones de Random Forest de ejemplo."""
    return pd.DataFrame([
        {
            "date": "2026-11-30",
            "base": "EUR",
            "quote": "USD",
            "last_rate": 1.15,
            "predicted_next_rate": 1.16,
        }
    ])


@pytest.fixture
def evaluation():
    """Devuelve métricas de evaluación frente al baseline."""
    return pd.DataFrame([
        {
            "base": "EUR",
            "quote": "USD",
            "mae": 0.008,
            "rmse": 0.012,
            "baseline_mae": 0.010,
            "baseline_rmse": 0.015,
            "improvement_pct": 20.0,
            "beats_baseline": True,
        }
    ])


# TEST 1: Generación de informes mock
def test_mock_report(metrics):
    config = AppConfig(ai_mode="mock")
    client = AIClient(config)

    report = client.generate_report(metrics)

    assert "EUR/USD" in report
    assert "1.1500" in report
    assert "8.50%" in report


# TEST 2: Rechazo de métricas vacías
def test_empty_metrics():
    config = AppConfig(ai_mode="mock")
    client = AIClient(config)

    with pytest.raises(AIInputError, match="No hay métricas"):
        client.generate_report(pd.DataFrame())


# TEST 3: Rechazo de modos incorrectos
def test_invalid_mode(metrics):
    config = AppConfig(ai_mode="incorrecto")
    client = AIClient(config)

    with pytest.raises(
        AIConfigurationError,
        match="Modo de IA no válido",
    ):
        client.generate_report(metrics)


# TEST 4: OpenAI sin API key
def test_real_without_api_key(metrics):
    config = AppConfig(
        ai_mode="real",
        ai_provider="openai",
        openai_api_key="",
    )

    client = AIClient(config)

    with pytest.raises(
        AIConfigurationError,
        match="Falta la API key del proveedor openai",
    ):
        client.generate_report(metrics)


# TEST 5: Simulación de OpenAI
@patch("divisas_app.ai_client.OpenAI")
def test_real_report(mock_openai, metrics):
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = (
        "Informe financiero generado"
    )

    mock_openai.return_value.chat.completions.create.return_value = (
        mock_response
    )

    config = AppConfig(
        ai_mode="real",
        ai_provider="openai",
        openai_api_key="clave_de_prueba",
    )

    client = AIClient(config)
    report = client.generate_report(metrics)

    assert report == "Informe financiero generado"

    mock_openai.return_value.chat.completions.create.assert_called_once()


# TEST 6: Simulación de NVIDIA
@patch("divisas_app.ai_client.OpenAI")
def test_nvidia_report(mock_openai, metrics):
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = (
        "Informe generado por NVIDIA"
    )

    mock_openai.return_value.chat.completions.create.return_value = (
        mock_response
    )

    config = AppConfig(
        ai_mode="real",
        ai_provider="nvidia",
        nvidia_api_key="clave_ficticia",
        nvidia_model="nvidia/nemotron-3.5-super-vl-120b-a12b",
    )

    client = AIClient(config)
    report = client.generate_report(metrics)

    assert report == "Informe generado por NVIDIA"

    mock_openai.assert_called_once_with(
        api_key="clave_ficticia",
        base_url="https://integrate.api.nvidia.com/v1",
        timeout=30.0,
        max_retries=2,
    )

    mock_openai.return_value.chat.completions.create.assert_called_once()

    kwargs = (
        mock_openai.return_value.chat.completions.create.call_args.kwargs
    )

    assert kwargs["model"] == (
        "nvidia/nemotron-3.5-super-vl-120b-a12b"
    )


# TEST 7: NVIDIA sin API key
def test_nvidia_without_api_key(metrics):
    config = AppConfig(
        ai_mode="real",
        ai_provider="nvidia",
        nvidia_api_key="",
        nvidia_model="nvidia/nemotron-3.5-super-vl-120b-a12b",
    )

    client = AIClient(config)

    with pytest.raises(
        AIConfigurationError,
        match="Falta la API key del proveedor nvidia",
    ):
        client.generate_report(metrics)


# TEST 8: Contrato tipado de respuesta
def test_typed_response(metrics):
    config = AppConfig(ai_mode="mock")
    client = AIClient(config)

    response = client.generate_response(metrics)

    assert isinstance(response, AIResponse)
    assert response.provider == "mock"
    assert response.model == "deterministic-mock"
    assert response.mode == "mock"
    assert isinstance(response.content, str)
    assert response.content


# TEST 9: Interpretación de predicciones
def test_mock_predictions(metrics, predictions):
    client = AIClient(AppConfig(ai_mode="mock"))

    response = client.generate_response(
        metrics=metrics,
        predictions=predictions,
    )

    assert "Random Forest" in response.content
    assert "1.150000" in response.content
    assert "1.160000" in response.content
    assert "+0.010000" in response.content


# TEST 10: Evaluación frente al baseline
def test_mock_evaluation(metrics, evaluation):
    client = AIClient(AppConfig(ai_mode="mock"))

    response = client.generate_response(
        metrics=metrics,
        evaluation=evaluation,
    )

    assert "Evaluación histórica del modelo" in response.content
    assert "0.008000" in response.content
    assert "0.010000" in response.content
    assert "+20.00%" in response.content
    assert "Random Forest supera al baseline" in response.content


# TEST 11: Modelo inferior al baseline
def test_model_worse_than_baseline(metrics, evaluation):
    evaluation = evaluation.copy()
    evaluation.loc[0, "mae"] = 0.012
    evaluation.loc[0, "improvement_pct"] = -20.0
    evaluation.loc[0, "beats_baseline"] = False

    client = AIClient(AppConfig(ai_mode="mock"))

    response = client.generate_response(
        metrics=metrics,
        evaluation=evaluation,
    )

    assert "El baseline obtiene mejores resultados" in response.content
    assert "-20.00%" in response.content
    assert "0 de 1 pares" in response.content


# TEST 12: Proveedor incorrecto
def test_invalid_provider(metrics):
    config = AppConfig(
        ai_mode="real",
        ai_provider="incorrecto",
    )

    client = AIClient(config)

    with pytest.raises(
        AIConfigurationError,
        match="Proveedor de IA no válido",
    ):
        client.generate_response(metrics)


# TEST 13: Proveedor sin modelo configurado
def test_missing_model(metrics):
    config = AppConfig(
        ai_mode="real",
        ai_provider="nvidia",
        nvidia_api_key="clave_ficticia",
        nvidia_model="",
    )

    client = AIClient(config)

    with pytest.raises(
        AIConfigurationError,
        match="Falta el modelo del proveedor nvidia",
    ):
        client.generate_response(metrics)


# TEST 14: Error de comunicación con el proveedor
@patch("divisas_app.ai_client.OpenAI")
def test_provider_error(mock_openai, metrics):
    mock_openai.return_value.chat.completions.create.side_effect = (
        OpenAIError("Error simulado")
    )

    config = AppConfig(
        ai_mode="real",
        ai_provider="openai",
        openai_api_key="clave_ficticia",
    )

    client = AIClient(config)

    with pytest.raises(
        AIProviderError,
        match="Error de comunicación con openai",
    ):
        client.generate_response(metrics)


# TEST 15: Respuesta sin resultados
@patch("divisas_app.ai_client.OpenAI")
def test_missing_choices(mock_openai, metrics):
    mock_response = MagicMock()
    mock_response.choices = []

    mock_openai.return_value.chat.completions.create.return_value = (
        mock_response
    )

    config = AppConfig(
        ai_mode="real",
        ai_provider="openai",
        openai_api_key="clave_ficticia",
    )

    client = AIClient(config)

    with pytest.raises(
        AIResponseError,
        match="La API no devolvió ninguna respuesta",
    ):
        client.generate_response(metrics)


# TEST 16: Respuesta vacía
@patch("divisas_app.ai_client.OpenAI")
def test_empty_response(mock_openai, metrics):
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = " "

    mock_openai.return_value.chat.completions.create.return_value = (
        mock_response
    )

    config = AppConfig(
        ai_mode="real",
        ai_provider="openai",
        openai_api_key="clave_ficticia",
    )

    client = AIClient(config)

    with pytest.raises(
        AIResponseError,
        match="La API no devolvió un informe",
    ):
        client.generate_response(metrics)


# TEST 17: Integración completa de estadísticas, ML e IA
@patch("divisas_app.ai_client.OpenAI")
def test_complete_ai_payload(
    mock_openai,
    metrics,
    predictions,
    evaluation,
):
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = (
        "Informe completo de inteligencia financiera"
    )

    mock_openai.return_value.chat.completions.create.return_value = (
        mock_response
    )

    config = AppConfig(
        ai_mode="real",
        ai_provider="nvidia",
        nvidia_api_key="clave_ficticia",
        nvidia_model="modelo-de-prueba",
    )

    client = AIClient(config)

    response = client.generate_response(
        metrics=metrics,
        predictions=predictions,
        evaluation=evaluation,
    )

    kwargs = (
        mock_openai.return_value.chat.completions.create.call_args.kwargs
    )

    payload = json.loads(kwargs["messages"][1]["content"])

    assert payload["metrics"][0]["mean_rate"] == 1.15
    assert payload["predictions"][0]["predicted_next_rate"] == 1.16
    assert payload["evaluation"][0]["mae"] == 0.008
    assert payload["evaluation"][0]["baseline_mae"] == 0.010

    assert isinstance(response, AIResponse)
    assert response.provider == "nvidia"
    assert response.model == "modelo-de-prueba"
    assert response.mode == "real"
    assert response.content == (
        "Informe completo de inteligencia financiera"
    )
