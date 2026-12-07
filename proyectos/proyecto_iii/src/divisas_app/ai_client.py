
import json
import logging
from dataclasses import dataclass
from typing import Protocol

import pandas as pd
from openai import OpenAI, OpenAIError

from .config import AppConfig

logger = logging.getLogger("divisas_app")


class AIClientError(RuntimeError):
    """Error general del servicio de inteligencia artificial."""


class AIConfigurationError(AIClientError, ValueError):
    """Error de configuración del proveedor."""


class AIInputError(AIClientError, ValueError):
    """Datos de entrada incorrectos."""


class AIProviderError(AIClientError):
    """Error de comunicación con el proveedor."""


class AIResponseError(AIClientError):
    """Respuesta vacía o incorrecta del proveedor."""


@dataclass(frozen=True)
class AIResponse:
    """Contrato común de respuesta de inteligencia artificial."""

    content: str
    provider: str
    model: str
    mode: str


class AIProvider(Protocol):
    """Interfaz común para todos los proveedores."""

    def generate(
        self,
        metrics: pd.DataFrame,
        predictions: pd.DataFrame | None = None,
        evaluation: pd.DataFrame | None = None,
    ) -> AIResponse:
        ...


class MockProvider:
    """Proveedor simulado sin llamadas externas."""

    def generate(
        self,
        metrics: pd.DataFrame,
        predictions: pd.DataFrame | None = None,
        evaluation: pd.DataFrame | None = None,
    ) -> AIResponse:

        logger.info("Generando informe en modo mock")

        lines = [
            "# Informe de divisas",
            "",
            "Modo: MOCK (sin IA real)",
            "",
            "## Resumen de cotizaciones",
            "",
        ]

        for _, row in metrics.iterrows():
            lines.append(
                f"- {row['base']}/{row['quote']}: "
                f"media {row['mean_rate']:.4f}, "
                f"variación {row['variation_pct']:+.2f}%"
            )

        if predictions is not None and not predictions.empty:

            lines.extend([
                "",
                "## Interpretación de predicciones Random Forest",
                "",
            ])

            for _, row in predictions.iterrows():

                current = float(row["last_rate"])
                predicted = float(row["predicted_next_rate"])
                delta = predicted - current

                lines.append(
                    f"- {row['base']}/{row['quote']}: "
                    f"cotización actual {current:.6f}, "
                    f"predicción {predicted:.6f}, "
                    f"variación estimada {delta:+.6f}."
                )

        if evaluation is not None and not evaluation.empty:

            lines.extend([
                "",
                "## Evaluación histórica del modelo",
                "",
                ("Comparación con el baseline: "
                "la siguiente cotización es igual a la actual."),
                "",
            ])

            for _, row in evaluation.iterrows():

                mae = float(row["mae"])
                baseline_mae = float(row["baseline_mae"])
                rmse = float(row["rmse"])
                baseline_rmse = float(row["baseline_rmse"])

                if mae < baseline_mae:
                    conclusion = "Random Forest supera al baseline."
                elif mae > baseline_mae:
                    conclusion = "El baseline obtiene mejores resultados."
                else:
                    conclusion = "Ambos modelos obtienen el mismo MAE."

                improvement = (
                    f"{(1 - mae / baseline_mae) * 100:+.2f}%"
                    if baseline_mae > 0
                    else "N/D"
                )

                lines.append(
                    f"- **{row['base']}/{row['quote']}**: "
                    f"MAE RF={mae:.6f}, "
                    f"MAE baseline={baseline_mae:.6f}, "
                    f"RMSE RF={rmse:.6f}, "
                    f"RMSE baseline={baseline_rmse:.6f}. "
                    f"Mejora relativa del MAE: {improvement}. "
                    f"{conclusion}"
                )

            total = len(evaluation)

            better = int(
                (
                    evaluation["mae"]
                    < evaluation["baseline_mae"]
                ).sum()
            )

            lines.extend([
                "",
                (f"Random Forest supera al baseline "
                f"en {better} de {total} pares evaluados."),
            ])

        lines.extend([
            "",
            "## Limitaciones",
            "",
            "Las predicciones son experimentales.",
            "La evaluación histórica no garantiza resultados futuros.",
            "El modelo puede obtener peores resultados que el baseline.",
            "El informe no constituye una recomendación de inversión.",
        ])

        return AIResponse(
            content="\n".join(lines),
            provider="mock",
            model="deterministic-mock",
            mode="mock",
        )


class OpenAICompatibleProvider:
    """Proveedor común para OpenAI y NVIDIA."""

    def __init__(
        self,
        provider: str,
        api_key: str,
        model: str,
        base_url: str | None = None,
    ):
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.base_url = base_url

    def generate(
        self,
        metrics: pd.DataFrame,
        predictions: pd.DataFrame | None = None,
        evaluation: pd.DataFrame | None = None,
    ) -> AIResponse:

        if not self.api_key:
            raise AIConfigurationError(
                f"Falta la API key del proveedor {self.provider}"
            )

        if not self.model:
            raise AIConfigurationError(
                f"Falta el modelo del proveedor {self.provider}"
            )

        payload = {
            "metrics": json.loads(
                metrics.to_json(orient="records")
            ),
            "predictions": (
                json.loads(predictions.to_json(orient="records"))
                if predictions is not None
                else []
            ),
            "evaluation": (
                json.loads(evaluation.to_json(orient="records"))
                if evaluation is not None
                else []
            ),
        }

        logger.info(
            "Generando informe mediante %s",
            self.provider,
        )

        try:

            client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url,
                timeout=30.0,
                max_retries=2,
            )

            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Eres un analista de datos financieros. "
                            "Redacta en español un informe Markdown "
                            "profesional y estructurado. "
                            "Analiza las estadísticas históricas. "
                            "Interpreta las predicciones de Random Forest "
                            "comparándolas con la cotización actual. "
                            "El modelo predice diferencias entre "
                            "cotizaciones consecutivas. "
                            "Si recibes métricas de evaluación, "
                            "compara MAE y RMSE con el baseline "
                            "para cada par de divisas. "
                            "El baseline supone que la siguiente "
                            "cotización será igual a la actual. "
                            "Un error inferior indica mejor rendimiento. "
                            "Identifica los pares donde Random Forest "
                            "supera al baseline y donde no lo supera. "
                            "Interpreta la mejora relativa del MAE. "
                            "No compares directamente errores absolutos "
                            "de divisas con escalas diferentes. "
                            "Distingue evaluación histórica, "
                            "observaciones y predicciones futuras. "
                            "No presentes el MAE como una probabilidad "
                            "de acierto ni como un intervalo de confianza. "
                            "No inventes cifras ni causas económicas. "
                            "No atribuyas causalidad al modelo. "
                            "No generes predicciones adicionales. "
                            "Explica las limitaciones de las estimaciones. "
                            "No proporciones recomendaciones de inversión."
                        ),
                    },
                    {
                        "role": "user",
                        "content": json.dumps(
                            payload,
                            ensure_ascii=False,
                        ),
                    },
                ],
            )

        except OpenAIError as error:

            logger.error(
                "Error del proveedor %s: %s",
                self.provider,
                type(error).__name__,
            )

            raise AIProviderError(
                f"Error de comunicación con {self.provider}"
            ) from error

        if not response.choices:
            raise AIResponseError(
                "La API no devolvió ninguna respuesta"
            )

        report = response.choices[0].message.content

        if not report or not report.strip():
            raise AIResponseError(
                "La API no devolvió un informe"
            )

        return AIResponse(
            content=report,
            provider=self.provider,
            model=self.model,
            mode="real",
        )


class AIClient:
    """Cliente unificado de inteligencia artificial."""

    def __init__(self, config: AppConfig):
        self.config = config

    def _get_provider(self) -> AIProvider:

        if self.config.ai_mode == "mock":
            return MockProvider()

        if self.config.ai_mode != "real":
            raise AIConfigurationError("Modo de IA no válido")

        if self.config.ai_provider == "nvidia":

            return OpenAICompatibleProvider(
                provider="nvidia",
                api_key=self.config.nvidia_api_key,
                model=self.config.nvidia_model,
                base_url="https://integrate.api.nvidia.com/v1",
            )

        if self.config.ai_provider == "openai":

            return OpenAICompatibleProvider(
                provider="openai",
                api_key=self.config.openai_api_key,
                model=self.config.openai_model,
            )

        raise AIConfigurationError("Proveedor de IA no válido")

    def generate_response(
        self,
        metrics: pd.DataFrame,
        predictions: pd.DataFrame | None = None,
        evaluation: pd.DataFrame | None = None,
    ) -> AIResponse:
        """Genera una respuesta tipada del proveedor seleccionado."""

        if metrics.empty:
            raise AIInputError(
                "No hay métricas para generar el informe"
            )

        provider = self._get_provider()

        return provider.generate(
            metrics,
            predictions,
            evaluation,
        )

    def generate_report(
        self,
        metrics: pd.DataFrame,
        predictions: pd.DataFrame | None = None,
        evaluation: pd.DataFrame | None = None,
    ) -> str:
        """Mantiene la compatibilidad con los consumidores anteriores."""

        return self.generate_response(
            metrics,
            predictions,
            evaluation,
        ).content
