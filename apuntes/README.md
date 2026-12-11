# DSIA — Guía de decisión y plantilla de examen

> Apuntes de consulta rápida. Basados en los tres exámenes de prueba, los requisitos obligatorios y los diagramas de los proyectos I, II y III. Las elecciones y ejemplos adicionales son propuestas de diseño, no respuestas únicas del profesor.

## Índice

1. [Análisis de negocio](#1-análisis-de-negocio)
2. [Procesamiento de datos](#2-procesamiento-de-datos)
3. [Modelo de datos y almacenamiento](#3-modelo-de-datos-y-almacenamiento)
4. [Modelos de predicción](#4-modelos-de-predicción)
5. [Automatización y fiabilidad](#5-automatización-y-fiabilidad)
6. [Arquitectura y pipeline](#6-arquitectura-y-pipeline)
7. [Impacto empresarial](#7-impacto-empresarial)

**Antes de responder:** identifica qué quiere mejorar la empresa, qué fuentes tiene, cada cuánto cambian, cuándo necesita decidir y quién ejecuta la decisión. Todo el diseño debe responder a esas cinco cuestiones. Las puntuaciones (1+1+1+1+1+3+2) corresponden a los ejemplos, no necesariamente al examen definitivo.

---

## 1. Análisis de negocio

### a) Problema

**Plantilla:** La empresa tiene dificultades para [problema] debido a [causa]. Esto provoca [coste o consecuencia]. Se propone integrar [datos] para anticipar [riesgo], generar [acción] y mejorar [resultado empresarial].

### b) KPIs: cómo elegirlos

Escoge tres indicadores que midan el problema directamente, la eficiencia de la operación y el impacto económico o de servicio. No confundas métricas técnicas del modelo con resultados de negocio.

| Si el problema es… | KPIs adecuados (y sentido deseado) |
|---|---|
| Roturas de stock | % SKU-tienda-días sin stock ↓; inventario medio ↓ sin perjudicar servicio; % demanda servida ↑ |
| Saturación hospitalaria | Tiempo medio de espera ↓; horas por encima del umbral de ocupación ↓; % camas operativas ocupadas dentro de la capacidad prevista |
| Fraude financiero | Pérdidas por fraude en € ↓; recall de fraudes confirmados ↑; tasa de falsos positivos ↓ |
| Falta de bicicletas | % estación-horas sin bicicletas ↓; % estación-horas sin anclajes libres ↓; viajes atendidos ↑ |
| Averías industriales | Horas de parada no planificada ↓; coste de mantenimiento ↓; disponibilidad de equipos ↑ |
| Abandono de clientes | Tasa de abandono ↓; retención ↑; coste por cliente retenido ↓ |

**Cómo redactar:** indica numerador, denominador, unidad y periodo cuando tenga sentido. Ej.: tasa de rotura de stock = SKU-tienda-días sin stock / SKU-tienda-días observados × 100. Para fraude, recall = TP/(TP+FN); tasa de falsos positivos = FP/(FP+TN). La precisión de alertas = TP/(TP+FP) es otra medida distinta.

### c) Decisión empresarial

**Plantilla:** Con [indicador/predicción], el sistema recomendará [acción] a [responsable], antes de que ocurra [problema]. Se registrará si se ejecutó y su resultado.

Si preguntan por falsos positivos y negativos: un FP alerta sobre un caso legítimo (fricción, revisiones y coste); un FN no detecta un problema real (pérdidas o daño). Explica cuál es más costoso en el contexto y cómo equilibrarlos. En fraude y salud no automatices decisiones de alto impacto sin las salvaguardas del caso.

---

## 2. Procesamiento de datos

### a) ¿Batch, micro-batch o streaming?

**Regla de decisión:** manda el plazo de reacción del negocio, no el hecho de que la fuente sea una API.

| Elegir | Cuándo | Ejemplos y justificación |
|---|---|---|
| Batch | La decisión puede esperar a una ejecución programada | Histórico mensual, ventas diarias, calendario, previsión nocturna. Menor complejidad y coste. |
| Micro-batch | Actualizaciones frecuentes, pero toleran cierta demora | Consultar stock o una API cada 5–15 min, si el negocio tolera esa latencia. |
| Streaming | La decisión debe producirse al recibir eventos | Operaciones sospechosas, cambios de ocupación o alarmas urgentes. Permite reaccionar con baja latencia. |
| Híbrido | Se necesita histórico periódico y reacción inmediata | Fraude: perfiles y entrenamiento batch + scoring streaming. Inventario: previsión diaria + stock intradía. |

**Ejemplos de clase:** Proyecto I = batch bajo demanda; II = entrenamiento bajo demanda y previsión diaria; III = batch mensual y nocturno. Aunque GBFS sea una fuente en vivo, el proyecto III consulta el estado una vez por noche: no es streaming.

**Plantilla:** Procesaría [fuentes] mediante batch cada [periodo], porque [latencia admisible]. Utilizaría [streaming/micro-batch] para [eventos] si [necesidad de reacción]. De lo contrario, evitaría esa complejidad.

### a.1) Kafka: dónde se coloca y cuándo elegirlo

**Kafka pertenece a la ingesta streaming, no a la transformación ni a la orquestación.** Se coloca después de las fuentes que producen eventos (operaciones, sensores, movimientos de stock) y antes de los consumidores que los procesan. Es un bus de eventos: recibe, conserva durante una retención configurable y distribuye mensajes mediante topics. Permite desacoplar fuentes y consumidores, escalar y recuperar eventos.

| Si el enunciado pide… | Qué elegir y por qué |
|---|---|
| Procesar un CSV o consultar una API una vez al día | Batch con Python/SQL; Kafka no aporta una ventaja necesaria. |
| Actualizar indicadores cada pocos minutos | Micro-batch si la demora es aceptable; Kafka solo si se justifica un flujo continuo de eventos. |
| Detectar fraude al recibir una operación | Kafka para ingesta + procesador streaming (p. ej., Flink) para validar, enriquecer y puntuar con baja latencia. |
| Monitorizar ingresos, altas y camas continuamente | Kafka si se dispone de eventos y se necesita actualización inmediata. |
| Recalcular reposición ante movimientos de stock | Kafka si se exige reacción continua; micro-batch si bastan actualizaciones periódicas. |
| Combinar entrenamiento histórico y respuesta urgente | Arquitectura híbrida: batch para históricos y entrenamiento; Kafka y procesamiento streaming para eventos recientes. |

**Posición en el pipeline (arquitectura híbrida):**

```text
Fuentes históricas → Ingesta batch ────────────→ Bronze
Fuentes de eventos → Kafka ───────────────────→ Bronze
                        └→ Procesador streaming → Validación / enriquecimiento
                                                → Inferencia → Decisión → Alertas
Bronze → Validación → Silver → Gold → Entrenamiento → Modelo aprobado
Gold → Perfiles/features actualizados → Enriquecimiento e inferencia online
```

La rama rápida evita tener que esperar a que finalice un lote histórico. Los eventos inválidos se envían a cuarentena (o dead-letter topic) y se reprocesan tras corregirlos. Bronze conserva los originales; Kafka no sustituye al almacenamiento histórico. Si no hace falta una rama rápida, basta la ruta batch.

**Kafka vs. Flink vs. Airflow:** Kafka transporta eventos; Flink los procesa (ventanas, estado, deduplicación, eventos tardíos y checkpoints); Airflow coordina tareas batch y dependencias. Para un volumen pequeño puede bastar un consumidor Python sin Flink. Redis es opcional para consultar perfiles/features de baja latencia, no para transportar eventos.

**Respuesta reutilizable para el examen:** Utilizaría Apache Kafka como bus de eventos para ingerir [eventos] continuamente, desacoplar productores y consumidores y permitir una respuesta en [latencia requerida]. Los eventos se conservarían en Bronze para garantizar trazabilidad y se validarían y enriquecerían mediante [procesador streaming] antes de aplicar el modelo y las reglas de negocio. La rama batch mantendría históricos, perfiles y modelos actualizados. Monitorizaría el retraso de consumo y la latencia de extremo a extremo, y utilizaría checkpoints e identificadores únicos para recuperar el procesamiento sin duplicar efectos.

**Ejemplo de clase:** los proyectos I, II y III son batch; consultar GBFS una vez por noche no justifica Kafka. En el caso FinBank de prueba, sí se justifica un bus de eventos por las alertas en tiempo casi real.

### b) ¿ETL o ELT?

| Elegir | Orden | Cuándo |
|---|---|---|
| ETL | Extract → Transform → Load | Hay que transformar, filtrar o minimizar antes de cargar en el destino. Ej.: impedir que identificadores sensibles lleguen a una plataforma no autorizada. |
| ELT | Extract → Load → Transform | Se necesita conservar los originales y transformar posteriormente. Encaja con Bronze → Silver → Gold y facilita auditoría y reprocesado. |

Pueden coexistir: una minimización previa a la carga y un ELT sobre los datos permitidos. En hospital/fraude, Bronze debe estar restringido si conserva datos sensibles.

### c) Transformaciones: cuáles elegir

| Situación del enunciado | Qué hacer |
|---|---|
| Fuentes con formatos diferentes | Normalizar nombres, tipos, unidades y fechas; mapear a esquema canónico. |
| Datos procedentes de varios sistemas | Join por clave de negocio: cliente_id, station_id, producto_id, etc. |
| Datos repetidos | Deduplicar por ID de evento o clave compuesta; upsert idempotente. |
| Ventas anuladas / devoluciones | Registrar reversión ligada al original; calcular importe/unidades netos. No confundir reversión con duplicado. |
| Eventos fuera de orden | Usar event_time, ventanas y watermark si streaming; reconciliar eventos tardíos y corregir agregados. |
| Nulos o valores imposibles | Validar campos obligatorios y rangos; cuarentena con motivo. No imputar indiscriminadamente. |
| Necesidad de predecir | Agregar al nivel del target; generar lags, medias móviles y variables de calendario sin usar datos futuros. |
| Datos personales | Minimización, pseudonimización y accesos restringidos. |

**Plantilla:** Validaría [reglas específicas], normalizaría [campos], eliminaría duplicados mediante [ID], integraría [tablas] mediante [FK] y calcularía [agregados]. Los registros inválidos pasan a cuarentena y se reprocesan tras corregirlos.

---

## 3. Modelo de datos y almacenamiento

### a) ¿Qué tablas crear?

1. Identifica las entidades principales del enunciado: clientes, productos, estaciones, hospitales, dispositivos…
2. Identifica los eventos: ventas, viajes, transacciones, ingresos, mediciones…
3. Define qué significa una fila (granularidad): una operación, una estación-hora, un producto-tienda-día.
4. Define una PK única y las FK para unir las tablas. Si la clave es compuesta, especifícala.
5. Añade predicciones, acciones y ejecuciones si se necesitan para auditoría y feedback.

| Elegir | Cuándo | Ejemplo |
|---|---|---|
| Dimensión | Describe el contexto y sus atributos | DIM_CLIENTE, DIM_PRODUCTO, DIM_ESTACION |
| Hecho | Registra eventos o mediciones | FACT_OPERACION, FACT_VENTA, FACT_ESTACION_HORA |
| Tabla de estado | Foto de un recurso en un instante | STOCK, OCUPACION, ESTADO_ESTACION |
| Tabla de resultado | Predicciones, alertas, acciones e histórico | PREDICCION, ALERTA, EJECUCION |

### b) Cardinalidad

- **1:N**: un cliente tiene muchas operaciones; una operación pertenece a un cliente.
- **1:1**: una estación tiene una única fila de estado actual, si no se conserva histórico.
- **1:N con histórico**: una estación tiene muchos snapshots con diferentes timestamps.
- **N:M**: usar tabla intermedia si ambas entidades pueden relacionarse varias veces. Ej.: un pedido contiene varios productos y un producto aparece en varios pedidos.

### c) ¿Qué guardar en cada capa?

| Capa | Qué contiene | Por qué |
|---|---|---|
| Bronze / Raw | Originales, metadatos de origen y fecha de ingesta | Auditoría, recuperación, reprocesamiento |
| Silver | Datos válidos, tipados, deduplicados, integrados | Información consistente y reutilizable |
| Gold | Agregados, KPIs, features y modelo analítico | Consumo de negocio y preparación para ML |
| Resultados | Predicción, acción, estado, versión de modelo, run_id | Trazabilidad y medición de impacto |

**¿Qué tecnología de almacenamiento?** CSV/Parquet para datasets por lotes y proyectos sencillos; object storage/data lake para gran volumen de raw e histórico; SQL/PostgreSQL para consultas relacionales y resultados estructurados; almacén analítico si hay grandes agregaciones; Redis como feature store online si el scoring exige lecturas rápidas. No uses todas a la vez sin necesidad.

**Retención:** justificarla por finalidad, auditoría, políticas internas y requisitos aplicables. No inventar un plazo legal. Para datos sensibles, cifrado, roles, minimización y borrado conforme a políticas.

**Plantilla:** Usaría [tablas] relacionadas por [claves], con granularidad [nivel]. Bronze conserva [raw]; Silver contiene [datos validados]; Gold ofrece [agregados/features]. Almaceno [resultados y versiones] para reproducir decisiones.

*Diagrama ER: se añadirá en el archivo específico.*

---

## 4. Modelos de predicción

### a) Target: ¿qué quiero anticipar?

El target es la variable real que el modelo aprende a predecir. Define la entidad y, si corresponde, el horizonte. En clasificación el target es la etiqueta; la probabilidad es una salida del modelo.

| Si el enunciado pide… | Target | Tipo de problema |
|---|---|---|
| Cuántos productos se venderán | Unidades futuras por producto/tienda/día | Regresión / previsión temporal |
| Cuántos pacientes llegarán | Llegadas por hospital/hora | Regresión de conteos |
| Qué estación se quedará sin bicis | Salidas y llegadas por estación/hora; simular stock después | Regresión de conteos + reglas |
| Si una operación es fraudulenta | Fraude confirmado (0/1) | Clasificación binaria |
| Si un cliente dejará la entidad | Abandono en los próximos N días (0/1) | Clasificación binaria |
| Si una máquina fallará pronto | Avería en las próximas N horas (0/1) | Clasificación binaria |
| Detectar patrones raros sin etiquetas | No hay target supervisado; score de anomalía | Detección de anomalías |

### b) Features: ¿qué datos escoger?

Escoge variables que estén relacionadas con el objetivo y que estén disponibles cuando se emite la predicción. Nunca uses la etiqueta futura como entrada (data leakage).

| Caso | Features útiles |
|---|---|
| Demanda | Ventas pasadas, día/hora, festivos, promociones, precio, disponibilidad |
| Hospital | Llegadas y altas pasadas, calendario, ocupación actual, camas y plantilla operativa |
| Fraude | Importe, tipo, hora, dispositivo, país, frecuencia reciente, desviación del perfil habitual |
| Bicicletas | Salidas/llegadas pasadas, estación, hora, festivos, meteorología prevista |
| Averías | Temperatura, vibraciones, horas de uso, mantenimiento, lecturas recientes |

Para previsión temporal: lags y medias móviles del pasado; separar temporalmente train/validation/test. Para fraude: etiquetas de casos confirmados en entrenamiento, no el resultado de la investigación futura como feature.

### c) ¿Qué algoritmo elegir y por qué?

| Modelo | Cuándo elegirlo | Justificación / métrica |
|---|---|---|
| Media histórica / perfil horario / naive | Siempre como baseline de previsión | Simple y permite comprobar que ML aporta valor; MAE |
| Regresión lineal | Target numérico, relación sencilla, interpretabilidad | Fácil de explicar y barato; MAE/RMSE |
| HistGradientBoosting Regressor | Target numérico con datos tabulares y relaciones no lineales | Combina histórico, calendario y otras features; MAE |
| HistGradientBoosting con pérdida Poisson | Conteos no negativos (viajes, llegadas) | Adecuado para conteos; se usó en proyecto III; MAE |
| Logistic Regression | Clasificación binaria, explicabilidad y baseline | Probabilidad de clase, modelo interpretable; precision/recall |
| Gradient Boosting Classifier | Clasificación tabular con relaciones complejas | Detecta interacciones y patrones; PR-AUC, precision/recall |
| Random Forest | Regresión o clasificación no lineal | Alternativa robusta, permite comparar resultados; métrica según tarea |
| Isolation Forest | No hay etiquetas suficientes de anomalías | Aprende patrones atípicos; score no equivale a probabilidad de fraude; revisión de alertas |
| ARIMA / modelos de series | Serie histórica con patrones temporales y pocas variables | Baseline temporal razonable; MAE |
| LLM | Redactar un informe a partir de resultados calculados | No sustituye a un predictor numérico ni al motor de reglas; en proyectos II/III se usa Nemotron |

**Métricas:** MAE = error absoluto medio en unidades reales; RMSE penaliza errores grandes; R² compara ajuste con una referencia media. Si hay fraude o clases raras, accuracy sola engaña: utiliza precision/recall, PR-AUC y coste de FP/FN. No impongas un umbral de gate sin justificarlo; puede definirse frente a una baseline.

### d) Integración: entrenamiento frente a inferencia

- **Entrenamiento:** histórico validado → features/target en Gold → train/validación/test → gate de rendimiento → registro de modelo aprobado.
- **Inferencia:** datos recientes validados + mismas definiciones de features + modelo aprobado → predicciones.
- **Cuándo entrenar:** cuando haya nuevos históricos suficientes (ej. mensual), o si cae el rendimiento. No entrenar necesariamente en cada predicción.
- **Cuándo inferir:** cuando se deba decidir (diario/nocturno en previsión; por evento en fraude urgente).
- **Almacenamiento:** entidad, horizonte/fecha objetivo, predicción, fecha de generación, run_id, versión del modelo.
- **Fallback:** si el modelo nuevo no supera el gate, conservar el anterior aprobado.

### e) Acción empresarial

| Predicción | Motor de decisión |
|---|---|
| Demanda de producto | Comparar demanda prevista durante plazo de entrega con stock disponible y pedidos pendientes; calcular reposición considerando stock de seguridad. |
| Ocupación prevista | Comparar con capacidad operativa y recursos; recomendar refuerzos o coordinación a planificación. |
| Score de fraude | Combinar score y reglas; priorizar alertas para analistas. No bloquear exclusivamente por anomalía estadística. |
| Salidas/llegadas de bicis | Simular stock con capacidad de cada estación; recomendar traslados antes de saturación/vacío. |
| Riesgo de avería | Recomendar inspección preventiva y priorizar equipos críticos. |

**Respuesta reutilizable:** El target será [variable, entidad, horizonte]. Utilizaré [features]. Emplearé [modelo] porque [motivo]. Entrenaré con Gold, comparando con una baseline y validando antes de registrar la versión aprobada. La inferencia combinará datos recientes y el modelo, guardando resultados con fecha y versión. El motor de decisión aplicará [regla] para recomendar [acción] a [responsable].

---

## 5. Automatización y fiabilidad

### ¿Qué tecnología de orquestación y procesamiento elegir?

| Tecnología | Cuándo elegirla |
|---|---|
| CLI | Ejecución bajo demanda (proyecto I). No es suficiente por sí sola si se exige autonomía periódica. |
| Cron | Una tarea periódica sencilla, pocas dependencias. |
| GitHub Actions | Automatizar jobs programados, tests y proyectos pequeños/medianos; proyectos II y III. |
| Airflow | Muchos procesos batch con dependencias, calendarios, reintentos y backfills. |
| Kafka (ingesta streaming) | Bus de eventos después de las fuentes; desacopla productores/consumidores y permite conservar y volver a consumir eventos dentro de su retención. No es un orquestador. |
| Flink / Spark Structured Streaming | Procesamiento continuo con ventanas, estado, deduplicación y checkpoints si el volumen/latencia lo exige. |
| Python / Pandas / SQL | Transformaciones sencillas o moderadas. Evita Spark si no hay necesidad de distribuir procesamiento. |

### Plantilla de fiabilidad y cuándo aplicar cada mecanismo

| Requisito | Qué responder | Cuándo / por qué |
|---|---|---|
| Ejecución automática | Scheduler con frecuencia, dependencias y reintentos | Siempre que se requiera autonomía. Streaming usa consumidores persistentes, no un cron por evento. |
| Reintentos | Timeout y reintentos con backoff | Fallos temporales de APIs, red o servicios. No insistir indefinidamente ante datos inválidos. |
| Cuarentena | Guardar registros inválidos con motivo, corregir y reprocesar | Fallos de datos; no mezclar con registros correctos. |
| Recuperación | Bronze inmutable + reejecución/backfill de particiones | Fallo de una etapa o necesidad de corregir transformaciones. |
| Checkpoints | Guardar progreso/estado del consumidor | Streaming: continuar desde último progreso consistente. |
| Idempotencia | ID único, upsert/MERGE o reemplazo de partición | Evitar duplicados al reejecutar o recibir un evento repetido. También evitar alertas/pedidos duplicados. |
| Data Quality Gate | Bloquear publicación cuando la calidad es insuficiente | Un fallo grave afecta todo el lote o vuelve insegura la decisión. Los errores aislados se pueden separar si es aceptable. |
| Model Gate | No promover un modelo peor que el umbral/baseline | Entrenamiento o actualización de modelo. Mantener modelo anterior válido. |
| Fallback | Estado degraded y publicar resultados calculados si falla LLM | Solo si el componente fallido no es esencial. Si falla una entrada crítica, bloquear o marcar resultados obsoletos. |
| Monitorización | Logs, run_id, latencia, tasa de errores, frescura y alertas | Siempre. En streaming, además lag de consumo; en ML, rendimiento/drift cuando haya información. |
| Seguridad | Cifrado, autenticación, permisos por roles, minimización | Especialmente hospital y FinTech; proteger raw, resultados y logs. |
| Trazabilidad | ID de evento, fuente, timestamp, run_id, versión de modelo/reglas y decisión | Permite reconstruir qué sucedió y auditar resultados. |
| Escalabilidad | Incrementales, particiones, paralelización y escalado de consumidores | Cuando aumenta volumen/frecuencia; justificar coste y necesidad. |

**Respuesta reutilizable:** Automatizaré [tareas] con [orquestador] cada [frecuencia], controlando dependencias. Ante fallos transitorios aplicaré reintentos; si los datos son incorrectos, cuarentena y reprocesamiento desde Bronze. Garantizaré idempotencia con [clave] y [upsert/reemplazo]. Monitorizaré [latencia/frescura/errores] mediante logs y alertas. Registraré run_id, fuentes y versiones y protegeré datos con cifrado y acceso por roles.

---

## 6. Arquitectura y pipeline

**Pregunta central según el profesor.** Aquí se construirá el diagrama específico en otro archivo. No dibujar una secuencia de tecnologías sin función.

### Decisiones que debes tomar antes de dibujar

| Si necesitas… | Incluye… |
|---|---|
| Consultar datos históricos y APIs periódicamente | Ingesta batch con frecuencia |
| Reaccionar inmediatamente | Kafka (ingesta de eventos) → procesador streaming (Flink o consumidor) → validación/enriquecimiento → inferencia/decisión; copia de eventos a Bronze. |
| Reproducir ejecuciones | Bronze, cuarentena, reprocesamiento e idempotencia |
| Integrar fuentes | Validación, transformación y Silver |
| Calcular indicadores y features | Gold |
| Predecir el futuro | Entrenamiento, gate, registro e inferencia (datos nuevos + modelo) |
| Adoptar medidas | Motor de decisión (predicción + estado actual + reglas), almacenamiento de resultados |
| Informar a responsables | API, dashboard, alertas o archivos según consumidores |
| Evaluar si funciona | Feedback de resultados reales hacia Gold/entrenamiento y KPIs |
| Ejecutar de forma autónoma | Orquestador, dependencias y monitorización |

### Tres flujos que debes explicar

**Datos:** origen → ingesta → almacenamiento → validación → transformación → análisis → consumo.

**Control:** frecuencia, dependencias, reintentos, errores, gates, alertas técnicas y recuperación.

**Negocio:** dato → predicción/indicador → regla → recomendación/acción → consumidor → resultado real.

### Qué NO hacer

- Kafka por defecto si todo es batch; Airflow si un scheduler sencillo basta.
- Entrenar el modelo para cada inferencia sin justificación.
- Conectar el registro de modelos a inferencia sin una entrada de features recientes.
- Mandar datos inválidos directamente al motor de decisión.
- Terminar únicamente en un dashboard si se requieren acciones o alertas automáticas.
- Usar LLM para inventar predicciones o tomar decisiones sin reglas ni supervisión.

*Diagramas ER y pipeline: se desarrollarán por separado.*

---

## 7. Impacto empresarial

### ¿Cómo demostrar una mejora?

| Situación | Método |
|---|---|
| Existe histórico previo | Comparar KPIs antes y después en periodos equivalentes, ajustando estacionalidad y volumen. |
| Hay varias tiendas/centros/zonas | Piloto frente a grupo comparable si es viable; controlar diferencias iniciales. |
| Todavía no se despliega | Backtesting temporal o simulación de decisiones; medir resultados reales después. |
| No se conocen aún las etiquetas | Esperar confirmación y cruzar predicciones con resultados posteriores. |

### Relación entre arquitectura e impacto

| Etapa | Cómo contribuye |
|---|---|
| Ingesta y Silver | Datos completos y consistentes; menos errores en decisiones. |
| Gold | KPIs y variables que permiten medir el problema. |
| Modelo | Anticipa riesgos o necesidades. |
| Motor de decisión | Convierte previsiones en acciones concretas. |
| Serving | Hace llegar la acción a tiempo al sistema o responsable. |
| Feedback | Registra si se ejecutó y su resultado; evalúa impacto y permite mejorar. |

**Plantilla:** Compararé [KPI 1, KPI 2, KPI 3] antes y después del sistema, controlando [estacionalidad/volumen] y, si es posible, con un grupo piloto. Silver asegura la fiabilidad de los datos; Gold permite calcular los indicadores; el modelo anticipa [riesgo]; el motor recomienda [acción]; el serving permite actuar a tiempo. Registraré resultados reales y aceptación de recomendaciones para medir el efecto y retroalimentar el sistema. No atribuiré toda mejora al modelo sin comprobarla.

Ejemplo FinTech: pérdidas por fraude por cada 1.000 operaciones, recall de casos confirmados y tasa de falsos positivos. Revisar además latencia y carga de analistas. Comparar con las reglas anteriores sin afirmar mejoras que todavía no se han medido.

---

## Resumen de decisiones en 30 segundos

| Pregunta mental | Respuesta según el caso |
|---|---|
| ¿Cuándo hay que reaccionar? | Batch si puede esperar; streaming si exige baja latencia. |
| ¿Necesito conservar originales? | Bronze + ELT, con las restricciones de privacidad necesarias. |
| ¿Qué predigo? | Número = regresión; clase 0/1 = clasificación; rareza sin etiquetas = anomalías. |
| ¿Qué hago con la predicción? | Comparar con estado actual y reglas para recomendar una acción. |
| ¿Dónde coloco Kafka? | Después de las fuentes de eventos, antes del procesamiento streaming y la persistencia raw. Solo si la latencia/volumen lo justifica. |
| ¿Cómo automatizo? | Cron/GitHub Actions si simple; Airflow si dependencias complejas; consumidor persistente si streaming. |
| ¿Qué pasa si falla? | Reintento, cuarentena, reproceso, gate o fallback según el fallo. |
| ¿Cómo sé si mejora? | KPIs antes/después, feedback, trazabilidad y grupo comparable si es viable. |

## Fuentes de estudio

- REQUISITOS OBLIGATORIOS.pdf: diagrama, flujo de datos/control/negocio, calidad, automatización, idempotencia, recuperación y justificación.
- Exámenes de ejemplo: RetailPlus, HospitalCare y FinBank (siete apartados y objetivos).
- Soluciones de diagramas del profesor: estructura común, ramas batch/streaming, feedback y convenciones.
- Diagramas DSIA: proyectos I, II y III (batch, GitHub Actions, gates, HistGradientBoosting, registro, inferencia, fallback y LLM para redactar).

Las tablas de elección tecnológica, ejemplos adicionales y plantillas son síntesis de estudio para adaptar, no transcripciones literales ni garantía de puntuación.
