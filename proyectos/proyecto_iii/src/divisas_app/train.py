
import logging
from pathlib import Path

import pandas as pd
from joblib import dump
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

from divisas_app.config import load_config

logger = logging.getLogger(__name__)

FEATURES = [
    "delta",
    "delta_lag_1",
    "delta_lag_2",
    "delta_lag_3",
]


def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    """Genera diferencias históricas por par de divisas."""

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["base", "quote", "date"])

    grouped = df.groupby(["base", "quote"])

    df["delta"] = grouped["rate"].diff()

    grouped_delta = df.groupby(["base", "quote"])["delta"]

    for lag in range(1, 4):
        df[f"delta_lag_{lag}"] = grouped_delta.shift(lag)

    return df


def prepare_data(df: pd.DataFrame) -> pd.DataFrame:
    """Prepara las variables y el objetivo de entrenamiento."""

    df = prepare_features(df)

    grouped = df.groupby(["base", "quote"])

    df["target"] = grouped["rate"].shift(-1)
    df["target_date"] = grouped["date"].shift(-1)

    df["target_delta"] = df["target"] - df["rate"]

    return df.dropna(
        subset=FEATURES + ["target_delta", "target_date"]
    ).copy()


def train_model(
    input_path: str = "datos/divisas.csv",
    model_path: str | None = None,
) -> dict:
    """Entrena y evalúa modelos de variación de cotizaciones."""

    # Cargamos la ruta del modelo desde la configuración.
    config = load_config(ai_mode="mock")
    model_path = model_path or config.model_path

    logger.info("Iniciando entrenamiento: %s", input_path)
    logger.info("Ruta del modelo: %s", model_path)

    df = prepare_data(pd.read_csv(input_path))

    if df.empty:
        raise ValueError("No hay suficientes datos para entrenar.")

    dates = sorted(df["date"].unique())

    if len(dates) < 5:
        raise ValueError(
            "Se necesitan al menos cinco fechas distintas."
        )

    split_idx = int(len(dates) * 0.8)
    split_date = dates[split_idx]

    # Evita utilizar objetivos del periodo de prueba
    # durante el entrenamiento.
    train_df = df[
        (df["date"] < split_date)
        & (df["target_date"] < split_date)
    ]

    test_df = df[df["date"] >= split_date]

    if train_df.empty or test_df.empty:
        raise ValueError(
            "La división temporal no produjo datos suficientes."
        )

    logger.info(
        "División temporal: %s | Train: %d | Test: %d",
        split_date,
        len(train_df),
        len(test_df),
    )

    models = {}
    predictions = []
    pair_metrics = []

    for (base, quote), group_train in train_df.groupby(
        ["base", "quote"]
    ):
        group_test = test_df[
            (test_df["base"] == base)
            & (test_df["quote"] == quote)
        ]

        if group_train.empty or group_test.empty:
            continue

        model = RandomForestRegressor(
            n_estimators=100,
            random_state=42,
            n_jobs=-1,
        )

        model.fit(
            group_train[FEATURES],
            group_train["target_delta"],
        )

        predicted_delta = model.predict(group_test[FEATURES])

        # Reconstrucción de la cotización futura.
        predicted_rate = (
            group_test["rate"].to_numpy() + predicted_delta
        )

        result = group_test[
            [
                "date",
                "base",
                "quote",
                "rate",
                "target",
                "target_delta",
            ]
        ].copy()

        result["predicted_delta"] = predicted_delta
        result["prediction"] = predicted_rate
        result["baseline_prediction"] = result["rate"]

        mae = mean_absolute_error(
            result["target"],
            result["prediction"],
        )

        rmse = mean_squared_error(
            result["target"],
            result["prediction"],
        ) ** 0.5

        baseline_mae = mean_absolute_error(
            result["target"],
            result["baseline_prediction"],
        )

        baseline_rmse = mean_squared_error(
            result["target"],
            result["baseline_prediction"],
        ) ** 0.5

        improvement = (
            (1 - mae / baseline_mae) * 100
            if baseline_mae > 0
            else None
        )

        pair_metrics.append(
            {
                "base": base,
                "quote": quote,
                "mae": float(mae),
                "rmse": float(rmse),
                "baseline_mae": float(baseline_mae),
                "baseline_rmse": float(baseline_rmse),
                "improvement_pct": improvement,
                "beats_baseline": bool(mae < baseline_mae),
                "train_rows": len(group_train),
                "test_rows": len(group_test),
            }
        )

        predictions.append(result)

        # Tras evaluar, reentrenamos para producción
        # con todos los datos históricos disponibles.
        production_data = df[
            (df["base"] == base)
            & (df["quote"] == quote)
        ]

        model.fit(
            production_data[FEATURES],
            production_data["target_delta"],
        )

        models[(base, quote)] = model

        logger.info(
            "%s/%s | MAE RF: %.6f | MAE baseline: %.6f",
            base,
            quote,
            mae,
            baseline_mae,
        )

    if not predictions:
        raise ValueError("No se pudieron evaluar los modelos.")

    results = pd.concat(predictions, ignore_index=True)
    metrics_by_pair = pd.DataFrame(pair_metrics)

    model_file = Path(model_path)
    model_file.parent.mkdir(parents=True, exist_ok=True)

    dump(
        {
            "models": models,
            "features": FEATURES,
            "target_type": "delta",
        },
        model_file,
        compress=3,
    )

    results.to_csv(
        model_file.parent / "predicciones_test.csv",
        index=False,
    )

    metrics_by_pair.to_csv(
        model_file.parent / "metricas_por_par.csv",
        index=False,
    )

    metrics = {
        "mae": float(
            mean_absolute_error(
                results["target"],
                results["prediction"],
            )
        ),
        "rmse": float(
            mean_squared_error(
                results["target"],
                results["prediction"],
            ) ** 0.5
        ),
        "baseline_mae": float(
            mean_absolute_error(
                results["target"],
                results["rate"],
            )
        ),
        "num_models": len(models),
        "train_rows": len(train_df),
        "test_rows": len(results),
        "pairs_beating_baseline": int(
            metrics_by_pair["beats_baseline"].sum()
        ),
    }

    pd.DataFrame([metrics]).to_csv(
        model_file.parent / "metricas_modelo.csv",
        index=False,
    )

    logger.info("Modelo guardado en %s", model_file)
    logger.info("Entrenamiento completado: %s", metrics)

    return metrics


if __name__ == "__main__":
    config = load_config(ai_mode="mock")

    logging.basicConfig(
        level=config.log_level,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    train_model()
