
import logging
from pathlib import Path

import pandas as pd

from .ai_client import AIClient
from .config import load_config
from .inference import ExchangeRateAnalyzer
from .logging_config import setup_logging
from .preprocess import ExchangeRatePreprocessor
from .sklearn_inference import predict_next_rates


def run_pipeline(
    input_path: str,
    output_dir: str,
    ai_mode: str | None = None,
):
    """Carga, valida, limpia, analiza, predice y exporta los datos."""

    # 1. Configuramos los logs y cargamos la configuración
    setup_logging(output_dir)
    logger = logging.getLogger("divisas_app")
    config = load_config(ai_mode)

    logger.info("Iniciando pipeline de divisas")

    # 2. Creamos la carpeta de resultados
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    # 3. Cargamos el dataset
    processor = ExchangeRatePreprocessor(input_path)
    df = processor.load_data()

    logger.info("Registros cargados: %s", len(df))

    # 4. Validamos los registros
    validos, invalidos = processor.validate_data(df)

    logger.info("Registros válidos: %s", len(validos))
    logger.info("Registros inválidos: %s", len(invalidos))

    # 5. Eliminamos duplicados
    limpios, duplicados = processor.remove_duplicates(validos)

    logger.info("Duplicados detectados: %s", len(duplicados))
    logger.info("Registros limpios: %s", len(limpios))

    # 6. Calculamos las estadísticas
    analyzer = ExchangeRateAnalyzer(limpios)
    report = analyzer.generate_report()

    logger.info("Métricas calculadas correctamente")

    # 7. Exportamos los CSV
    limpios.to_csv(output / "divisas_limpias.csv", index=False)
    invalidos.to_csv(output / "registros_invalidos.csv", index=False)
    duplicados.to_csv(output / "duplicados.csv", index=False)
    report.to_csv(output / "metricas_divisas.csv", index=False)

    logger.info("Archivos CSV guardados en: %s", output)

    # 8. Realizamos predicciones con sklearn
    model_path = Path(config.model_path)
    predicciones = None
    evaluacion = None

    if model_path.exists():
        logger.info("Cargando modelo sklearn: %s", model_path)

        predicciones = predict_next_rates(
            limpios,
            model_path=str(model_path),
        )

        predicciones.to_csv(
            output / "predicciones_sklearn.csv",
            index=False,
        )

        logger.info(
            "Predicciones sklearn generadas: %s",
            len(predicciones),
        )

        # Cargamos las métricas históricas de evaluación
        ruta_evaluacion = (
            model_path.parent / "metricas_por_par.csv"
        )

        if ruta_evaluacion.exists():

            evaluacion = pd.read_csv(ruta_evaluacion)

            pares_analizados = report[
                ["base", "quote"]
            ].drop_duplicates()

            evaluacion = evaluacion.merge(
                pares_analizados,
                on=["base", "quote"],
                how="inner",
            )

            evaluacion.to_csv(
                output / "evaluacion_modelo.csv",
                index=False,
            )

            logger.info(
                "Métricas de evaluación cargadas para %s pares",
                len(evaluacion),
            )

        else:
            logger.warning(
                "No se encuentran las métricas de evaluación en %s",
                ruta_evaluacion,
            )

    else:
        logger.warning(
            "No se encuentra el modelo sklearn en %s. "
            "Ejecuta primero: uv run python -m divisas_app.train",
            model_path,
        )

    # 9. Inicializamos el cliente de IA
    ai_client = AIClient(config)

    logger.info(
        "Generando informe de IA en modo %s",
        config.ai_mode,
    )

    # 10. Generamos una respuesta tipada de IA
    respuesta = ai_client.generate_response(
        metrics=report,
        predictions=predicciones,
        evaluation=evaluacion,
    )

    informe_path = output / "informe_ia.md"

    informe_path.write_text(
        respuesta.content,
        encoding="utf-8",
    )

    logger.info(
        "Informe generado mediante %s, modelo %s",
        respuesta.provider,
        respuesta.model,
    )

    logger.info(
        "Informe de IA guardado en: %s",
        informe_path,
    )

    # 11. Resumen del procesamiento mediante logging
    logger.info("Resumen del procesamiento")
    logger.info("Registros originales: %s", len(df))
    logger.info("Registros válidos: %s", len(validos))
    logger.info("Registros inválidos: %s", len(invalidos))
    logger.info("Duplicados: %s", len(duplicados))
    logger.info("Registros limpios: %s", len(limpios))
    logger.info("Resultados guardados en: %s", output)

    logger.info("Pipeline finalizado correctamente")

    return report
