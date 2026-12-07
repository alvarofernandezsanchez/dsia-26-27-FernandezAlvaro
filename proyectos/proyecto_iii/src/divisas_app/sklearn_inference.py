
import logging
from pathlib import Path

import pandas as pd
from joblib import load

from divisas_app.train import FEATURES, prepare_features

logger = logging.getLogger(__name__)


def predict_next_rates(
    df: pd.DataFrame,
    model_path: str = "modelos/divisas_model.joblib",
) -> pd.DataFrame:
    """Predice la siguiente cotización mediante su variación."""

    if not Path(model_path).exists():
        logger.error("Modelo no encontrado: %s", model_path)
        raise FileNotFoundError(
            f"No se encuentra el modelo: {model_path}"
        )

    artifact = load(model_path)

    if artifact.get("target_type") != "delta":
        raise ValueError(
            "El modelo no es compatible. "
            "Es necesario reentrenarlo para predecir diferencias."
        )

    if artifact.get("features") != FEATURES:
        raise ValueError(
            "Las variables del modelo no coinciden "
            "con las variables de inferencia."
        )

    models = artifact["models"]

    df = prepare_features(df)

    latest = df.groupby(["base", "quote"]).tail(1)
    latest = latest.dropna(subset=FEATURES)

    predictions = []

    for _, row in latest.iterrows():
        pair = (row["base"], row["quote"])

        if pair not in models:
            logger.warning(
                "No existe modelo para %s/%s", *pair
            )
            continue

        features = pd.DataFrame(
            [{feature: row[feature] for feature in FEATURES}]
        )

        predicted_delta = float(
            models[pair].predict(features)[0]
        )

        last_rate = float(row["rate"])
        prediction = last_rate + predicted_delta

        predictions.append(
            {
                "date": row["date"].strftime("%Y-%m-%d"),
                "base": row["base"],
                "quote": row["quote"],
                "last_rate": last_rate,
                "predicted_next_rate": prediction,
            }
        )

        logger.info(
            "%s/%s | Actual: %.6f | Variación: %.6f | Predicción: %.6f",
            pair[0],
            pair[1],
            last_rate,
            predicted_delta,
            prediction,
        )

    logger.info(
        "Predicciones generadas: %d",
        len(predictions),
    )

    return pd.DataFrame(
        predictions,
        columns=[
            "date",
            "base",
            "quote",
            "last_rate",
            "predicted_next_rate",
        ],
    )
