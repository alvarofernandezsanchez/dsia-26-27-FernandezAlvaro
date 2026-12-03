# DIVISAS.AI — Intelligent FX Analytics

**Proyecto III — Desarrollo End-to-End de una solución de datos e inteligencia artificial**

Máster Universitario en Inteligencia Artificial Aplicada — Comillas ICAI

**Autor:** Álvaro Fernández Sánchez

**Aplicación desplegada:** https://divisasai.onrender.com/

---

## 1. Descripción del proyecto

DIVISAS.AI es una plataforma interactiva de análisis del mercado de divisas que integra procesamiento de datos reales, Machine Learning, inteligencia artificial generativa y visualización financiera.

La aplicación permite consultar cotizaciones históricas, comparar el comportamiento de diferentes divisas, generar predicciones y elaborar informes financieros automatizados.

El proyecto amplía las funcionalidades desarrolladas en los Proyectos I y II, integrándolas en una solución end-to-end accesible desde un navegador web.

## 2. Objetivos

- Automatizar la ingesta y actualización de cotizaciones reales.
- Procesar y validar datos financieros.
- Analizar la evolución histórica de diferentes divisas.
- Generar predicciones mediante modelos de Machine Learning.
- Evaluar los modelos frente a un baseline.
- Generar informes mediante inteligencia artificial generativa.
- Desplegar una aplicación web accesible.
- Incorporar mecanismos de monitorización, seguridad y pruebas automatizadas.

## 3. Funcionalidades

### Market Overview

- Actualización de cotizaciones mediante Frankfurter API.
- Seguimiento de 13 pares de divisas.
- Indicadores generales del mercado.
- Visualización interactiva de cotizaciones históricas.
- Consulta de las principales divisas y sus variaciones.

### Market Analytics

- Comparación simultánea de diferentes divisas.
- Selección de horizontes temporales.
- Cálculo de rentabilidad acumulada.
- Análisis de volatilidad.
- Distribución de variaciones diarias.
- Exportación de datos históricos en CSV.

### ML Forecast

- Actualización de datos previa a la inferencia.
- Predicción de la siguiente cotización disponible.
- Modelos Random Forest independientes por par de divisas.
- Comparación con un baseline de persistencia.
- Evaluación mediante MAE y RMSE.
- Visualización de resultados históricos mediante backtesting.
- Exportación de predicciones.

### AI Research

- Generación automatizada de informes financieros.
- Selección de divisas y periodos de análisis.
- Integración con NVIDIA y OpenAI.
- Modo mock sin consumo de servicios externos de IA.
- Protección mediante contraseña del modo real.
- Medición del tiempo de generación.
- Descarga de informes en Markdown.

### System Health

- Comprobación de disponibilidad del dataset y del modelo.
- Monitorización del volumen de datos.
- Detección de valores nulos y registros duplicados.
- Visualización de cobertura por divisa.
- Consulta de métricas históricas del modelo.
- Comprobación de conectividad con Frankfurter API.
- Medición de latencia y código HTTP.
- Comprobación de configuración de proveedores de IA.

## 4. Arquitectura del sistema

La aplicación sigue una arquitectura modular que separa la ingesta, el procesamiento, la inferencia, los servicios de inteligencia artificial y la interfaz de usuario.

```mermaid
flowchart TD
    A[Frankfurter API] --> B[Ingesta y procesamiento]
    B --> C[Validación con Pydantic]
    C --> D[Dataset CSV]
    D --> E[Análisis estadístico]
    D --> F[Random Forest]
    E --> G[AI Client]
    G --> H[NVIDIA / OpenAI / Mock]
    E --> I[Streamlit Dashboard]
    F --> I
    H --> I
    I --> J[Despliegue en Render]
    B --> K[Logging y monitorización]
    F --> K
    G --> K
    K --> L[System Health]
    L --> I
```

El sistema integra las diferentes etapas del ciclo de vida de una solución de datos e IA:

**Ingesta → Procesamiento → Inferencia → Servicio de IA → Aplicación → Despliegue → Monitorización**

## 5. Fuente de datos

La aplicación utiliza Frankfurter API como fuente de cotizaciones históricas de divisas.

Documentación oficial: https://frankfurter.dev/

Los datos se almacenan en `datos/divisas.csv` con la siguiente estructura:

| Variable | Descripción |
|---|---|
| date | Fecha de la cotización |
| base | Divisa base |
| quote | Divisa cotizada |
| rate | Tipo de cambio |

El procesamiento incluye:

- Consulta de nuevas cotizaciones.
- Actualización incremental del histórico.
- Validación mediante contratos de datos.
- Eliminación de registros duplicados.
- Ordenación temporal.
- Preparación de variables para los modelos predictivos.

Las cotizaciones corresponden a valores de referencia diarios, no a precios intradía en tiempo real.

## 6. Machine Learning

### Modelo predictivo

Se utiliza Random Forest Regressor, implementado mediante Scikit-learn.

Se entrena un modelo independiente para cada par de divisas, utilizando información histórica de sus cotizaciones.

### Variables de entrada

| Variable | Descripción |
|---|---|
| rate | Última cotización disponible |
| rate_lag_1 | Cotización anterior |
| rate_lag_2 | Cotización de dos observaciones anteriores |
| rate_lag_3 | Cotización de tres observaciones anteriores |

La variable objetivo corresponde a la siguiente cotización disponible.

### Configuración del modelo

- Algoritmo: Random Forest Regressor.
- Número de estimadores: 100.
- Random state: 42.
- Entrenamiento independiente por par de divisas.
- División temporal del dataset: 80 % entrenamiento y 20 % evaluación.
- Persistencia de modelos mediante Joblib.

### Resultados de evaluación

| Indicador | Resultado |
|---|---:|
| Modelos entrenados | 13 |
| Registros de entrenamiento | 14.326 |
| Registros de evaluación | 3.588 |
| MAE Random Forest | 0,557500 |
| RMSE Random Forest | 2,244938 |
| MAE Baseline | 0,083227 |

El baseline utiliza la última cotización disponible como estimación de la siguiente.

Los resultados muestran que Random Forest no supera al baseline en el MAE agregado. Esto evidencia la dificultad de predecir series financieras utilizando exclusivamente información histórica de cotizaciones.

Además, las métricas agregadas combinan divisas con diferentes escalas, por lo que la aplicación permite evaluar individualmente cada par.

El objetivo del proyecto no es garantizar rentabilidad financiera, sino implementar y evaluar un pipeline completo de Machine Learning de forma reproducible.

## 7. Inteligencia artificial generativa

El módulo de inteligencia artificial transforma estadísticas financieras calculadas previamente en informes interpretables.

La arquitectura separa el cálculo de métricas de la generación de lenguaje natural.

### Proveedores compatibles

- NVIDIA.
- OpenAI.
- Mock local.

El modo mock permite ejecutar y probar la aplicación sin depender de credenciales externas ni consumir servicios de pago.

El modo real utiliza un proveedor externo configurado mediante variables de entorno.

La inteligencia artificial generativa no interviene directamente en las predicciones numéricas de Random Forest. Su función es interpretar las estadísticas y generar informes financieros.

## 8. Stack tecnológico

| Tecnología | Función |
|---|---|
| Python 3.12 | Lenguaje principal |
| UV | Gestión de dependencias y entornos |
| Pandas | Procesamiento de datos |
| Pydantic | Validación y contratos de datos |
| Requests | Consumo de APIs |
| Scikit-learn | Machine Learning |
| Joblib | Persistencia de modelos |
| Streamlit | Interfaz web |
| Plotly | Visualización interactiva |
| OpenAI SDK | Integración con proveedores de IA |
| Python Logging | Registro de operaciones |
| Pytest | Pruebas automatizadas |
| Ruff | Calidad del código |
| GitHub Actions | Integración continua |
| Docker | Empaquetado reproducible |
| Render | Despliegue web |

## 9. Estructura del proyecto

```text
proyecto_iii/
├── .streamlit/
│   └── config.toml
├── assets/
│   └── styles.css
├── datos/
│   └── divisas.csv
├── modelos/
│   ├── divisas_model.joblib
│   ├── metricas_modelo.csv
│   └── predicciones_test.csv
├── src/
│   └── divisas_app/
│       ├── __init__.py
│       ├── ai_client.py
│       ├── cli.py
│       ├── config.py
│       ├── contract.py
│       ├── inference.py
│       ├── logging_config.py
│       ├── main.py
│       ├── preprocess.py
│       ├── sklearn_inference.py
│       └── train.py
├── tests/
│   ├── test_ai_client.py
│   ├── test_api.py
│   ├── test_app.py
│   ├── test_contract.py
│   ├── test_inference.py
│   ├── test_integration.py
│   ├── test_preprocess.py
│   └── test_sklearn_model.py
├── .dockerignore
├── .gitignore
├── .python-version
├── Dockerfile
├── app.py
├── pyproject.toml
├── uv.lock
└── README.md
```

## 10. Instalación y ejecución local

### Requisitos

- Python 3.12.
- Git.
- UV.

### Clonar el repositorio

```bash
git clone -b feature/proyecto-iii https://github.com/alvarofernandezsanchez/dsia-26-27-FernandezAlvaro.git
```

### Acceder al proyecto

```bash
cd dsia-26-27-FernandezAlvaro/proyectos/proyecto_iii
```

### Instalar dependencias

```bash
uv sync --frozen
```

### Ejecutar la aplicación

```bash
uv run streamlit run app.py
```

La aplicación estará disponible en:

http://localhost:8501

## 11. Configuración de inteligencia artificial

Para utilizar los proveedores reales, se debe crear un archivo `.env` en la raíz del proyecto.

```dotenv
AI_MODE=mock
AI_PROVIDER=nvidia

NVIDIA_API_KEY=
NVIDIA_MODEL=

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini

AI_ACCESS_PASSWORD=
LOG_LEVEL=INFO
```

Las credenciales deben ser proporcionadas por el usuario y nunca deben almacenarse en el repositorio.

Para ejecutar la aplicación cargando las variables de entorno:

```bash
uv run --env-file .env streamlit run app.py
```

El modo mock puede utilizarse sin configurar credenciales externas.

## 12. Empaquetado mediante Docker

El proyecto se ha empaquetado y probado localmente mediante Docker.

Para construir la imagen Docker, ejecutar:

```bash
docker build -t divisas-ai .
```

Ejecución en modo mock:

```bash
docker run --rm -p 8501:8501 divisas-ai
```

Ejecución con configuración de proveedores externos:

```bash
docker run --rm -p 8501:8501 --env-file .env divisas-ai
```

Docker permite reproducir el entorno de ejecución independientemente de la configuración local del equipo.

## 13. Testing e integración continua

El proyecto incorpora pruebas automatizadas mediante Pytest.

La suite contiene 39 pruebas que cubren:

- Validación de contratos de datos.
- Procesamiento de cotizaciones.
- Consumo de APIs.
- Inferencia y modelos predictivos.
- Integración de inteligencia artificial.
- Funcionamiento de la interfaz Streamlit.
- Monitorización de datos.
- Control de acceso al modo de IA real.

### Ejecutar las pruebas

```bash
uv run pytest -v
```

### Comprobar la calidad del código

```bash
uv run ruff check .
```

El repositorio incorpora un workflow de GitHub Actions que automatiza la instalación de dependencias, la ejecución de pruebas y las comprobaciones de calidad del código.

## 14. Despliegue

La aplicación está desplegada públicamente en Render.

**URL:** https://divisasai.onrender.com/

Configuración del servicio:

| Parámetro | Configuración |
|---|---|
| Plataforma | Render |
| Runtime | Python |
| Rama | feature/proyecto-iii |
| Root directory | proyectos/proyecto_iii |
| Build command | uv sync --frozen --no-dev |
| Start command | uv run streamlit run app.py --server.address=0.0.0.0 --server.port=$PORT |

El despliegue utiliza el entorno nativo de Python de Render. Docker constituye una alternativa independiente de empaquetado reproducible.

Las variables de entorno sensibles se gestionan desde la configuración privada del servicio.

La instancia gratuita puede entrar en suspensión durante periodos de inactividad, aumentando el tiempo de respuesta inicial.

## 15. Monitorización y seguridad

La aplicación incorpora un sistema de logging para registrar:

- Actualizaciones de datos.
- Ejecuciones de inferencia.
- Generación de informes.
- Tiempos de procesamiento de informes.
- Errores de ejecución.
- Comprobaciones de conectividad.

El apartado System Health permite consultar indicadores básicos de disponibilidad, calidad de datos y latencia de servicios externos.

Las medidas de seguridad implementadas incluyen:

- Gestión de credenciales mediante variables de entorno.
- Exclusión de archivos sensibles del repositorio.
- Exclusión de credenciales durante la construcción de imágenes Docker.
- Protección mediante contraseña del modo de IA real.
- Comparación de contraseñas mediante `hmac.compare_digest`.
- Ausencia de exposición pública de claves de API.

El control mediante contraseña constituye una protección básica y no sustituye a un sistema completo de autenticación y autorización.

## 16. Limitaciones y mejoras futuras

### Limitaciones actuales

- El modelo utiliza exclusivamente cotizaciones históricas.
- Random Forest no supera al baseline en la evaluación agregada.
- Las cotizaciones tienen frecuencia diaria.
- Los informes generativos pueden contener errores de interpretación.
- La disponibilidad de servicios externos depende de sus proveedores.
- El almacenamiento de la instancia gratuita de Render no garantiza persistencia tras reinicios.
- La monitorización es básica y no constituye una plataforma completa de observabilidad.

### Mejoras futuras

- Incorporación de indicadores macroeconómicos.
- Integración de tipos de interés, inflación y noticias financieras.
- Evaluación de modelos alternativos.
- Validación temporal mediante walk-forward validation.
- Evaluación mediante métricas normalizadas.
- Automatización del reentrenamiento.
- Incorporación de una base de datos persistente.
- Detección de data drift y model drift.
- Autenticación avanzada y limitación de peticiones.
- Monitorización continua de servicios.

## 17. Uso responsable de inteligencia artificial

La aplicación tiene una finalidad académica y experimental.

Las predicciones y los informes generados no constituyen recomendaciones de inversión.

Se han utilizado herramientas de inteligencia artificial como apoyo durante el desarrollo, la documentación, la resolución de errores y la elaboración de pruebas.

## 18. Autor

Álvaro Fernández Sánchez

Máster Universitario en Inteligencia Artificial Aplicada

Universidad Pontificia Comillas — ICAI

Proyecto III — Curso 2026/2027