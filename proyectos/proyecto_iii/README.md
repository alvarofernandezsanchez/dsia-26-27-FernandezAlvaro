
# DIVISAS.AI — Intelligent FX Analytics

**Proyecto III — Desarrollo End-to-End de una solución de datos e inteligencia artificial**

Máster Universitario en Inteligencia Artificial Aplicada — Comillas ICAI

**Autor:** Álvaro Fernández Sánchez

**Aplicación desplegada:** https://divisasai.onrender.com/

---

## 1. Descripción del proyecto

DIVISAS.AI es una plataforma interactiva de análisis del mercado de divisas que integra procesamiento de datos reales, Machine Learning, inteligencia artificial generativa y visualización financiera.

La aplicación permite consultar cotizaciones históricas, comparar el comportamiento de diferentes divisas, generar predicciones y elaborar informes financieros automatizados que interpretan tanto las estadísticas históricas como los resultados de los modelos predictivos.

El proyecto amplía las funcionalidades desarrolladas en los Proyectos I y II, integrándolas en una solución end-to-end accesible desde un navegador web.

En esta tercera iteración se ha mejorado el planteamiento predictivo, la arquitectura de integración con proveedores de inteligencia artificial, la configuración del sistema y la cobertura de pruebas automatizadas.

## 2. Objetivos

- Automatizar la ingesta y actualización de cotizaciones reales.
- Procesar y validar datos financieros.
- Analizar la evolución histórica de diferentes divisas.
- Predecir diferencias entre cotizaciones consecutivas mediante Machine Learning.
- Evaluar individualmente cada modelo frente a un baseline.
- Generar informes mediante inteligencia artificial generativa.
- Integrar estadísticas, predicciones y métricas de evaluación en los informes.
- Implementar una interfaz común para diferentes proveedores de IA.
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
- Predicción de diferencias entre cotizaciones consecutivas.
- Reconstrucción de la cotización futura estimada.
- Comparación con un baseline de persistencia.
- Evaluación individual mediante MAE y RMSE.
- Visualización de resultados históricos mediante backtesting.
- Exportación de predicciones.

### AI Research

- Generación automatizada de informes financieros.
- Selección de divisas y periodos de análisis.
- Integración con NVIDIA y OpenAI.
- Interfaz común para proveedores de inteligencia artificial.
- Contrato tipado de respuesta mediante AIResponse.
- Interpretación de estadísticas históricas.
- Interpretación de predicciones Random Forest.
- Comparación de métricas de evaluación frente al baseline.
- Identificación de limitaciones del modelo predictivo.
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
    D --> F[Preparación de variables temporales]

    F --> G[Random Forest por par]
    G --> H[Predicciones sklearn]
    G --> I[Evaluación histórica]
    J[Baseline de persistencia] --> I

    E --> K[AI Client]
    H --> K
    I --> K

    K --> L[Interfaz AIProvider]
    L --> M[NVIDIA]
    L --> N[OpenAI]
    L --> O[Mock local]

    M --> P[AIResponse]
    N --> P
    O --> P

    E --> Q[Streamlit Dashboard]
    H --> Q
    I --> Q
    P --> Q

    Q --> R[Despliegue en Render]

    B --> S[Logging y monitorización]
    G --> S
    K --> S
    S --> T[System Health]
    T --> Q

    U[Configuración mediante variables de entorno] --> G
    U --> K
    U --> Q
```

El sistema integra las diferentes etapas del ciclo de vida de una solución de datos e IA:

**Ingesta → Procesamiento → Inferencia → Servicio de IA → Aplicación → Despliegue → Monitorización**

### Principios de diseño

- Separación de responsabilidades.
- Reutilización de componentes entre CLI y Streamlit.
- Configuración externa mediante variables de entorno.
- Contratos de datos y respuestas tipadas.
- Independencia respecto al proveedor de inteligencia artificial.
- Reproducibilidad del entorno.
- Gestión explícita de errores.
- Registro de operaciones mediante logging.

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
- Identificación de registros inválidos.
- Eliminación de registros duplicados.
- Ordenación temporal.
- Preparación de variables para los modelos predictivos.

Las cotizaciones corresponden a valores de referencia diarios, no a precios intradía en tiempo real.

## 6. Machine Learning

### Modelo predictivo

Se utiliza Random Forest Regressor, implementado mediante Scikit-learn.

Se entrena un modelo independiente para cada par de divisas, utilizando información histórica de sus cotizaciones.

### Evolución respecto al Proyecto II

En el Proyecto II, Random Forest predecía directamente el nivel de la siguiente cotización.

Este planteamiento presentaba una limitación importante: los modelos basados en árboles tienen dificultades para extrapolar valores fuera del rango observado durante el entrenamiento.

En el Proyecto III se modifica la variable objetivo para predecir la diferencia entre dos cotizaciones consecutivas:

```text
target_delta = rate(t+1) - rate(t)
```

La predicción final se reconstruye mediante:

```text
predicted_rate(t+1) = rate(t) + predicted_delta
```

Este planteamiento permite modelizar las variaciones del tipo de cambio en lugar de depender directamente de sus niveles históricos.

### Variables de entrada

| Variable | Descripción |
|---|---|
| delta | Diferencia entre la cotización actual y la anterior |
| delta_lag_1 | Diferencia observada una cotización antes |
| delta_lag_2 | Diferencia observada dos cotizaciones antes |
| delta_lag_3 | Diferencia observada tres cotizaciones antes |

La variable objetivo corresponde a la diferencia entre la siguiente cotización disponible y la cotización actual.

Todas las variables predictivas se construyen utilizando información disponible en el momento de realizar la predicción.

### Configuración del modelo

- Algoritmo: Random Forest Regressor.
- Número de estimadores: 100.
- Random state: 42.
- Entrenamiento independiente por par de divisas.
- División temporal aproximada: 80 % entrenamiento y 20 % evaluación.
- Separación cronológica sin mezcla aleatoria de observaciones.
- Exclusión de objetivos de entrenamiento que cruzan la frontera temporal de evaluación.
- Persistencia de modelos mediante Joblib.
- Reentrenamiento final con los datos disponibles tras la evaluación histórica.

### Baseline de referencia

Se utiliza un baseline de persistencia:

```text
baseline(t+1) = rate(t)
```

Este baseline supone que la siguiente cotización será igual a la última cotización disponible.

La comparación permite determinar si Random Forest aporta valor predictivo respecto a una estrategia sencilla que no requiere entrenamiento.

### Resultados de evaluación

| Indicador | Resultado |
|---|---:|
| Modelos entrenados | 13 |
| Registros de entrenamiento para evaluación | 14.807 |
| Registros de evaluación | 3.705 |
| MAE Random Forest | 0,083158 |
| RMSE Random Forest | 0,333100 |
| MAE Baseline | 0,084194 |
| Mejora relativa del MAE agregado | 1,23 % |
| Pares que superan al baseline | 3 de 13 |

La mejora relativa se calcula mediante:

```text
Mejora (%) = (1 - MAE_RF / MAE_baseline) * 100
```

Un resultado positivo indica que Random Forest obtiene un MAE inferior al baseline.

Un resultado negativo indica que el baseline obtiene mejores resultados.

### Evaluación individual por par de divisas

| Par | Mejora relativa del MAE | Supera al baseline |
|---|---:|---|
| EUR/AUD | +4,20 % | Sí |
| EUR/CAD | -5,39 % | No |
| EUR/CHF | -5,60 % | No |
| EUR/CNY | -6,57 % | No |
| EUR/CZK | -19,39 % | No |
| EUR/DKK | -1,55 % | No |
| EUR/GBP | -7,70 % | No |
| EUR/HUF | +6,77 % | Sí |
| EUR/JPY | -14,57 % | No |
| EUR/NOK | +4,03 % | Sí |
| EUR/PLN | -10,43 % | No |
| EUR/SEK | -4,84 % | No |
| EUR/USD | -7,59 % | No |

### Interpretación de resultados

El modelo basado en diferencias obtiene un MAE agregado ligeramente inferior al baseline de persistencia.

Sin embargo, únicamente supera al baseline en 3 de los 13 pares analizados: AUD, HUF y NOK.

Por tanto, no puede concluirse que Random Forest sea sistemáticamente superior al baseline.

Las métricas agregadas combinan divisas con diferentes escalas, por lo que pueden estar condicionadas por aquellas que presentan mayores errores absolutos.

Por este motivo, se prioriza la evaluación individual de cada par y su mejora relativa respecto al baseline.

La modificación del planteamiento predictivo mejora la capacidad de representar variaciones, pero no elimina la dificultad inherente a la predicción de series financieras.

Los resultados corresponden a una evaluación histórica y no garantizan rendimiento futuro.

### Artefactos generados

| Archivo | Contenido |
|---|---|
| divisas_model.joblib | Modelos entrenados y variables predictivas |
| metricas_modelo.csv | Métricas agregadas |
| metricas_por_par.csv | MAE, RMSE y comparación individual con el baseline |
| predicciones_test.csv | Predicciones históricas del conjunto de evaluación |

Los modelos utilizados en producción se ajustan nuevamente con los datos disponibles después de realizar la evaluación temporal.

Las métricas históricas corresponden a los modelos evaluados antes de este ajuste final.

### Entrenamiento reproducible

Desde la carpeta del Proyecto III:

```bash
uv run python -m divisas_app.train
```

La ubicación del modelo se configura mediante la variable de entorno `MODEL_PATH`.

El objetivo del proyecto no es garantizar rentabilidad financiera, sino implementar y evaluar un pipeline completo de Machine Learning de forma reproducible.

## 7. Inteligencia artificial generativa

El módulo de inteligencia artificial transforma estadísticas financieras, predicciones y métricas de evaluación en informes interpretables.

La arquitectura separa el cálculo de métricas, la inferencia predictiva y la generación de lenguaje natural.

### Proveedores compatibles

- NVIDIA.
- OpenAI.
- Mock local.

El modo mock permite ejecutar y probar la aplicación sin depender de credenciales externas ni consumir servicios de pago.

El modo real utiliza un proveedor externo configurado mediante variables de entorno.

### Arquitectura de proveedores

```mermaid
flowchart TD
    A[Estadísticas históricas] --> D[AIClient]
    B[Predicciones Random Forest] --> D
    C[Métricas de evaluación] --> D

    D --> E[AIProvider Protocol]

    E --> F[MockProvider]
    E --> G[OpenAICompatibleProvider]

    G --> H[NVIDIA]
    G --> I[OpenAI]

    F --> J[AIResponse]
    H --> J
    I --> J

    J --> K[Informe Markdown]
```

El contrato `AIProvider` define una interfaz común para todos los proveedores.

`OpenAICompatibleProvider` reutiliza el SDK de OpenAI para comunicarse tanto con OpenAI como con NVIDIA mediante sus respectivos endpoints.

Esta arquitectura facilita la incorporación de nuevos proveedores sin modificar los consumidores del servicio.

### Contrato de respuesta

Todos los proveedores devuelven una respuesta tipada mediante `AIResponse`.

| Campo | Descripción |
|---|---|
| content | Contenido del informe generado |
| provider | Proveedor utilizado |
| model | Modelo de inteligencia artificial |
| mode | Modo de ejecución mock o real |

El contrato se implementa mediante una dataclass inmutable.

Se mantiene el método `generate_report()` para garantizar la compatibilidad con los consumidores anteriores.

### Gestión de errores

El cliente incorpora excepciones específicas:

| Excepción | Función |
|---|---|
| AIClientError | Error general del servicio de IA |
| AIConfigurationError | Configuración incorrecta |
| AIInputError | Datos de entrada incorrectos |
| AIProviderError | Error de comunicación con el proveedor |
| AIResponseError | Respuesta vacía o incorrecta |

Las llamadas externas incorporan timeout y reintentos controlados.

### Integración con Machine Learning

Los informes reciben tres conjuntos de información:

1. Estadísticas históricas de las divisas.
2. Predicciones generadas mediante Random Forest.
3. Métricas históricas de evaluación frente al baseline.

El proveedor interpreta:

- Evolución histórica de las cotizaciones.
- Dirección y magnitud de las variaciones estimadas.
- Diferencias entre cotizaciones actuales y futuras estimadas.
- MAE y RMSE de cada par.
- Mejora o empeoramiento frente al baseline.
- Limitaciones de las predicciones.

La integración está disponible tanto en Streamlit como en el pipeline ejecutado mediante CLI.

La inteligencia artificial generativa no interviene directamente en las predicciones numéricas de Random Forest.

Su función consiste en interpretar resultados previamente calculados, no en generar nuevas cotizaciones ni modificar las predicciones del modelo.

Las instrucciones del proveedor limitan la generación de cifras inventadas, interpretaciones causales injustificadas y recomendaciones de inversión.

Estas instrucciones reducen riesgos, pero no garantizan la ausencia de errores en los informes generativos.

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
| Python Protocol | Interfaz común de proveedores |
| Dataclasses | Contratos tipados de respuesta |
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
│   ├── metricas_por_par.csv
│   └── predicciones_test.csv
├── docs/
│   ├── Presentacion_divisas_ai.pdf
│   └── Presentacion_divisas_ai.pptx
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
├── .env.example
├── .gitignore
├── .python-version
├── AI_USAGE.md
├── Dockerfile
├── app.py
├── pyproject.toml
├── uv.lock
└── README.md
```

### Responsabilidades de los módulos

| Módulo | Responsabilidad |
|---|---|
| contract.py | Contratos y validación de datos |
| preprocess.py | Ingesta, actualización y limpieza |
| inference.py | Análisis estadístico |
| train.py | Entrenamiento y evaluación de modelos |
| sklearn_inference.py | Inferencia predictiva |
| ai_client.py | Integración de proveedores de IA |
| config.py | Configuración centralizada |
| logging_config.py | Configuración del registro de operaciones |
| main.py | Orquestación del pipeline |
| cli.py | Interfaz de línea de comandos |
| app.py | Interfaz web y visualización |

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

El modo mock permite utilizar las funcionalidades de inteligencia artificial sin configurar credenciales externas.

### Pipeline de procesamiento

El proyecto mantiene un pipeline independiente de la interfaz web.

Este pipeline permite ejecutar las etapas de procesamiento, validación, análisis, inferencia y generación de informes mediante la función `run_pipeline()`.

Ejemplo de ejecución:

```bash
uv run python -c "from divisas_app.main import run_pipeline; run_pipeline('datos/divisas.csv', 'resultados', 'mock')"
```

Los resultados se almacenan en la carpeta `resultados/`.

| Archivo | Contenido |
|---|---|
| divisas_limpias.csv | Registros válidos y sin duplicados |
| registros_invalidos.csv | Registros rechazados |
| duplicados.csv | Registros duplicados |
| metricas_divisas.csv | Estadísticas históricas |
| predicciones_sklearn.csv | Predicciones del modelo |
| evaluacion_modelo.csv | Evaluación histórica por par |
| informe_ia.md | Informe generado |

Los archivos asociados al modelo se generan cuando están disponibles los artefactos correspondientes.

## 11. Configuración del sistema

La configuración se gestiona mediante variables de entorno y el módulo `config.py`.

Se proporciona el archivo `.env.example` como plantilla reproducible sin credenciales reales.

### Crear el archivo de configuración

En PowerShell:

```powershell
Copy-Item .env.example .env
```

En Linux o macOS:

```bash
cp .env.example .env
```

### Variables de entorno

```dotenv
# Configuración de inteligencia artificial
AI_MODE=mock
AI_PROVIDER=nvidia

# NVIDIA
NVIDIA_API_KEY=
NVIDIA_MODEL=

# OpenAI
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini

# Protección del acceso a la IA real
AI_ACCESS_PASSWORD=

# Modelo de Machine Learning
MODEL_PATH=modelos/divisas_model.joblib

# Configuración de logging
LOG_LEVEL=INFO
```

| Variable | Función |
|---|---|
| AI_MODE | Selección del modo mock o real |
| AI_PROVIDER | Selección del proveedor |
| NVIDIA_API_KEY | Credencial privada de NVIDIA |
| NVIDIA_MODEL | Modelo de NVIDIA |
| OPENAI_API_KEY | Credencial privada de OpenAI |
| OPENAI_MODEL | Modelo de OpenAI |
| AI_ACCESS_PASSWORD | Contraseña de acceso al modo real |
| MODEL_PATH | Ubicación del modelo predictivo |
| LOG_LEVEL | Nivel de logging configurado |

La ruta del modelo se encuentra externalizada para evitar dependencias de ubicaciones codificadas directamente en los consumidores.

Las métricas y los resultados de evaluación se almacenan en la misma carpeta que el modelo.

Las credenciales deben ser proporcionadas por el usuario y nunca deben almacenarse en el repositorio.

Para ejecutar la aplicación cargando las variables de entorno:

```bash
uv run --env-file .env streamlit run app.py
```

El modo mock puede utilizarse sin configurar credenciales externas.

## 12. Empaquetado mediante Docker

El proyecto incorpora un Dockerfile para reproducir el entorno de ejecución.

Para construir la imagen Docker:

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

El archivo `.dockerignore` excluye entornos virtuales, credenciales y archivos temporales del contexto de construcción.

El despliegue público utiliza el entorno nativo de Python de Render. Docker constituye una alternativa independiente de empaquetado reproducible.

## 13. Testing e integración continua

El proyecto incorpora pruebas automatizadas mediante Pytest.

La suite incluye 49 casos de prueba que cubren:

- Validación de contratos de datos.
- Procesamiento de cotizaciones.
- Consumo de APIs.
- Preparación de variables temporales.
- Inferencia y modelos predictivos.
- Generación de informes mock.
- Integración simulada con NVIDIA y OpenAI.
- Contratos tipados de respuesta.
- Gestión de errores de configuración.
- Gestión de errores de proveedores externos.
- Detección de respuestas vacías.
- Interpretación de predicciones Random Forest.
- Interpretación de métricas frente al baseline.
- Integración de estadísticas, predicciones y evaluación.
- Funcionamiento de la interfaz Streamlit.
- Monitorización de datos.
- Control de acceso al modo de IA real.

### Pruebas de inteligencia artificial

El módulo `test_ai_client.py` contiene 17 pruebas específicas del cliente de inteligencia artificial.

Las llamadas a proveedores externos se simulan mediante `unittest.mock`, evitando dependencias de credenciales, disponibilidad de APIs y consumo de servicios externos.

### Ejecutar todas las pruebas

```bash
uv run pytest -v
```

### Ejecutar las pruebas del cliente de IA

```bash
uv run pytest tests/test_ai_client.py -v
```

### Comprobar la calidad del código

```bash
uv run ruff check .
```

### Integración continua

El repositorio incorpora un workflow de GitHub Actions que automatiza:

1. Preparación del entorno Python.
2. Instalación de UV.
3. Instalación de dependencias bloqueadas mediante uv.lock.
4. Ejecución de pruebas automatizadas.
5. Comprobaciones de calidad mediante Ruff.

La integración continua permite detectar errores antes de consolidar cambios en el repositorio.

## 14. Despliegue

La aplicación está desplegada públicamente en Render.

**URL:** https://divisasai.onrender.com/

Configuración del servicio:

| Parámetro | Configuración |
|---|---|
| Plataforma | Render |
| Runtime | Python |
| Rama de despliegue | feature/proyecto-iii |
| Root directory | proyectos/proyecto_iii |
| Build command | uv sync --frozen --no-dev |
| Start command | uv run streamlit run app.py --server.address=0.0.0.0 --server.port=$PORT |

El despliegue utiliza el entorno nativo de Python de Render.

Las variables de entorno sensibles se gestionan desde la configuración privada del servicio.

La instancia gratuita puede entrar en suspensión durante periodos de inactividad, aumentando el tiempo de respuesta inicial.

El almacenamiento local de la instancia no garantiza la persistencia de las actualizaciones realizadas tras reinicios o nuevos despliegues.

## 15. Monitorización y seguridad

La aplicación incorpora un sistema de logging para registrar:

- Actualizaciones de datos.
- Registros procesados, válidos e inválidos.
- Detección de duplicados.
- Entrenamiento de modelos.
- Ejecuciones de inferencia.
- Evaluación por par de divisas.
- Carga de artefactos predictivos.
- Generación de informes.
- Proveedores y modelos de IA utilizados.
- Tiempos de procesamiento de informes.
- Errores de ejecución.
- Comprobaciones de conectividad.

El apartado System Health permite consultar indicadores básicos de disponibilidad, calidad de datos y latencia de servicios externos.

### Seguridad

Las medidas de seguridad implementadas incluyen:

- Gestión de credenciales mediante variables de entorno.
- Plantilla de configuración sin credenciales reales.
- Exclusión de archivos sensibles del repositorio.
- Exclusión de credenciales durante la construcción de imágenes Docker.
- Protección mediante contraseña del modo de IA real.
- Comparación de contraseñas mediante `hmac.compare_digest`.
- Gestión explícita de errores de proveedores externos.
- Timeout y reintentos controlados en las llamadas de IA.

El control mediante contraseña constituye una protección básica y no sustituye a un sistema completo de autenticación y autorización.

La comprobación de configuración de los proveedores de IA no garantiza su disponibilidad efectiva.

## 16. Limitaciones y mejoras futuras

### Limitaciones actuales

- El modelo utiliza exclusivamente cotizaciones históricas.
- Random Forest únicamente supera al baseline en 3 de los 13 pares evaluados.
- La mejora del MAE agregado no implica superioridad generalizada del modelo.
- Las métricas agregadas combinan divisas con diferentes escalas.
- Las cotizaciones tienen frecuencia diaria.
- Las predicciones no incorporan intervalos de incertidumbre.
- La evaluación utiliza una división temporal histórica.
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
- Selección automática del modelo o baseline según el rendimiento histórico.
- Incorporación de estimaciones de incertidumbre.
- Automatización del reentrenamiento.
- Incorporación de una base de datos persistente.
- Detección de data drift y model drift.
- Autenticación avanzada y limitación de peticiones.
- Monitorización continua de servicios.

## 17. Uso responsable de inteligencia artificial

La aplicación tiene una finalidad académica y experimental.

Las predicciones y los informes generados no constituyen recomendaciones de inversión.

La inteligencia artificial generativa interpreta resultados calculados previamente, sin sustituir el proceso de entrenamiento, evaluación o inferencia numérica.

Se han utilizado herramientas de inteligencia artificial como apoyo durante el desarrollo, la documentación, la resolución de errores y la elaboración de pruebas.

El uso de estas herramientas se documenta en el archivo [AI_USAGE.md](AI_USAGE.md).

Los resultados del modelo se presentan de forma transparente, incluyendo aquellos casos en los que el baseline obtiene mejores resultados.

## 18. Autor

Álvaro Fernández Sánchez

Máster Universitario en Inteligencia Artificial Aplicada

Universidad Pontificia Comillas — ICAI

Proyecto III — Curso 2026/2027