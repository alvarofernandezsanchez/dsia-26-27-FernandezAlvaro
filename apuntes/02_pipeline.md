# 02 — Pipeline de datos: cómo construirlo y adaptarlo

[Volver al README](README.md) · [Modelo de datos](01_modelo_datos.md)

## 1. Decisiones antes de dibujar

| Pregunta | Si la respuesta es… | Qué incluir |
|---|---|---|
| ¿Cuándo hay que reaccionar? | Diario, semanal o bajo demanda | Batch: Python/SQL, CSV/API, cron o GitHub Actions. |
| | Segundos, continuamente | Kafka + procesador de eventos (p. ej. Flink). |
| | Histórico periódico y eventos urgentes | Dos ramas: batch histórico + streaming operativo. |
| ¿Qué se quiere conseguir? | Medir o calcular indicadores | Gold + reglas; no es obligatorio ML. |
| | Anticipar demanda, riesgo o averías | Entrenamiento, validación, registro e inferencia. |
| ¿Quién usa la salida? | Persona | Dashboard, alertas, revisión humana. |
| | Otro sistema | API, publicación o integración ERP. |
| ¿Hay datos sensibles? | Sí | Minimización/pseudonimización, cifrado, RBAC y auditoría. |
| ¿Se necesita un informe narrativo? | Sí | LLM después del motor de decisión, con fallback. |

No introducir Kafka, Airflow ni LLM por defecto. El Proyecto III usa batch mensual y nocturno con GitHub Actions: leer una API en vivo una vez por noche no lo convierte en streaming.

## 2. Convenciones de dibujo (Mermaid / Draw.io)

| Forma | Mermaid | Función |
|---|---|---|
| Rectángulo | `A["Proceso"]` | Ingesta, transformación, entrenamiento, inferencia o reglas. |
| Cilindro | `A[("Datos")]` | Almacenamiento persistente. |
| Rombo | `A{"Validación"}` | Gate de calidad o modelo. |
| Redondeado | `A(["Usuario"])` | Consumidor final. |
| Flecha continua | `A --> B` | Datos. |
| Flecha discontinua | `A -.-> B` | Control o errores. |
| Grupo | `subgraph ... end` | Agrupa componentes relacionados. |

Pon nombres de datos concretos en las cajas. Ejemplo: «Gold: ventas por producto y tienda + demanda histórica», no solo «Gold». Especifica el flujo y las dependencias.

## 3. Plantilla batch (adaptable a proyectos de clase)

```mermaid
flowchart LR
    H["Fuentes históricas: CSV, ERP, API"] --> B["Ingesta batch: frecuencia según negocio"]
    B --> RAW[("Bronze: copia original")]
    RAW --> DQ{"Validación: esquema, nulos, duplicados"}
    DQ -->|OK| CLEAN["Limpieza, cruces, normalización"]
    DQ -. KO .-> Q[("Cuarentena: registros y motivo")]
    Q -.-> R["Corregir y reprocesar"]
    R -.-> DQ
    DQ -. Error excesivo .-> STOP["Bloquear publicación"]
    CLEAN --> S[("Silver: datos integrados")]
    S --> A["Agregaciones y features"]
    A --> G[("Gold: KPIs y dataset")]
    G --> T["Entrenar y validar modelo"]
    T --> MG{"Gate: rendimiento mínimo"}
    MG -->|OK| REG[("Registro: modelo aprobado")]
    MG -. KO: mantener anterior .-> REG
    X["Fuentes recientes"] --> N["Ingesta y validación de datos nuevos"]
    N --> F["Features de inferencia"]
    REG --> P["Predicción"]
    F --> P
    P --> D["Motor de decisión: reglas y umbrales"]
    F --> D
    D --> OUT[("Predicciones y decisiones")]
    OUT --> API["API / dashboard / alertas"]
    API --> U(["Responsable de negocio"])
    U --> FB["Feedback y resultados reales"]
    FB --> G
    ORQ["Orquestador: horarios, dependencias, reintentos"] -.-> B
    ORQ -.-> N
    ORQ -.-> T
    ORQ -.-> D
    MON["Monitorización: logs, run_id, calidad, latencia, drift"] -.-> DQ
    MON -.-> MG
    MON -.-> P
    MON -.-> API
```

Si el caso no necesita ML, elimina entrenamiento, gate, registro e inferencia; conecta Gold con el motor de reglas. Si el caso necesita LLM, conéctalo después de las decisiones, y permite publicar resultados sin texto si falla. Los datos recientes deben pasar validación y usar transformaciones compatibles con el entrenamiento.

## 4. Ejemplo híbrido: FinTech (fraude)

![Pipeline FinTech horizontal](imagenes/pipeline_fintech.png)

```mermaid
flowchart LR
    H["CRM + histórico antifraude"] --> B["Batch / CDC"]
    X["Operaciones, accesos, dispositivos, ubicación"] --> K["Kafka: bus de eventos"]
    B --> RAW[("Bronze: originales")]
    K --> RAW
    RAW --> DQ{"Calidad batch"}
    DQ -->|OK| S[("Silver: limpio e integrado")]
    DQ -. KO .-> Q[("Cuarentena / DLQ: motivo")]
    Q -. Revisión y reproceso batch .-> DQ
    S --> G[("Gold: perfiles, KPIs y etiquetas")]
    G --> T["Entrenamiento + validación temporal"]
    T --> MG{"Gate: rendimiento mínimo"}
    MG -->|OK| REG[("Registro de modelos aprobados")]
    MG -. KO: mantener anterior .-> REG
    G --> FS[("Redis: features online")]
    K --> SP["Flink: validar, deduplicar, ventanas"]
    SP -. Inválidos .-> DLQ[("DLQ streaming")]
    DLQ -. Reprocesar .-> SP
    SP --> E["Enriquecer operación"]
    FS --> E
    E --> P["Scoring: probabilidad de fraude"]
    REG --> P
    P --> D["Decisión: score + reglas de negocio"]
    E --> D
    D --> OUT[("Scores y alertas priorizadas")]
    OUT --> API["API / herramienta de casos"]
    API --> U(["Analista antifraude"])
    U --> FB["Decisiones y fraude confirmado"]
    FB --> G
    ORQ["Airflow: batch, perfiles, training"] -.-> B
    ORQ -.-> DQ
    ORQ -.-> T
    MON["Monitorización: lag, latencia, drift, calidad"] -.-> K
    MON -.-> SP
    MON -.-> MG
    MON -.-> P
    MON -.-> D
```

### Cómo explicarlo (respuesta de examen)

**Flujo de datos:** Kafka recibe los eventos de operaciones. Flink los valida, deduplica y calcula variables de ventana. Se enriquecen con perfiles recientes de Redis y se puntúan en tiempo casi real. En paralelo, Bronze conserva los originales; el batch prepara Silver y Gold, actualiza perfiles y reentrena con las etiquetas confirmadas. Gold alimenta el registro de modelos a través del entrenamiento y el gate.

**Flujo de control:** Airflow automatiza las tareas batch y sus dependencias. El motor streaming mantiene checkpoints y offsets para recuperar eventos; se utilizan identificadores únicos e inserciones idempotentes. Se envían registros inválidos a cuarentena/DLQ, con reprocesamiento tras corregirlos. Se monitorizan latencia, lag, errores, calidad y drift. Si el modelo candidato no supera el gate se mantiene el modelo validado anterior.

**Flujo de negocio:** Se transforma el score en alertas priorizadas mediante reglas y se publican a los analistas. Las decisiones de alto impacto se someten a las políticas y supervisión humana. Las confirmaciones alimentan Gold, permitiendo medir falsos positivos, fraude detectado y pérdidas y reentrenar. No se bloquea una operación únicamente por anomalía estadística.

### Tecnologías: no confundir

- Kafka: bus de eventos; no es el modelo ni el motor principal de transformación.
- Flink: procesamiento continuo, ventanas, deduplicación, watermarks y checkpoints.
- Bronze: persistencia raw, no se sustituye automáticamente por Kafka.
- Redis: consulta rápida de perfiles; la rama batch/Gold actualiza los datos online.
- Airflow: orquesta batch, no procesa cada operación.
- FastAPI: sirve resultados; dashboard/herramienta de casos los consume.

## 5. Cambios según el enunciado

| Caso | Ingesta | Gold | Predicción | Decisión |
|---|---|---|---|---|
| Inventario | Batch ventas y proveedores + stock frecuente | Demanda, stock, lead time | Demanda futura | Reposición/alertas |
| Hospital | Batch planificación + eventos asistenciales | Ocupación por unidad, demanda | Saturación futura | Alertas de planificación, no decisiones clínicas |
| Fraude | Batch CRM/histórico + Kafka | Perfiles de riesgo, etiquetas | Clasificación/anomalías | Alertas y revisión |
| Bicicletas (Proyecto III) | Batch mensual y nocturno | Perfiles estación/hora | Salidas y llegadas | Simular stock y redistribuir |

## 6. Checklist antes de entregar

- [ ] Fuentes concretas y frecuencia de ingesta justificada.
- [ ] Bronze, calidad, Silver, Gold; transformaciones visibles.
- [ ] KO, cuarentena, reprocesamiento y bloqueo si la calidad es insuficiente.
- [ ] Si hay ML: entrenamiento separado de inferencia, datos recientes y modelo versionado.
- [ ] Motor de negocio, resultados, serving, consumidor y feedback.
- [ ] Orquestación y monitorización con flechas discontinuas.
- [ ] Idempotencia, recuperación, seguridad y trazabilidad explicadas.
- [ ] Cada flecha tiene sentido: datos, control o error.

Referencias: REQUISITOS OBLIGATORIOS, soluciones de los tres ejemplos del profesor y diagramas de proyectos I–III. Plantillas propuestas, no reproducción literal ni única solución correcta.
