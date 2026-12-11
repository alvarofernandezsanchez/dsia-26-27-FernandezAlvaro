# 01 — Modelo de datos (entidad-relación)

[Volver al README](README.md) · [Pipeline](02_pipeline.md)

> El profesor pide un modelo de datos sencillo, con cruce de tablas. Aunque informalmente se le llame «diagrama de clases», aquí interesa el diagrama entidad-relación (ER), no las clases de Python con métodos.

## Método rápido

1. Subraya las entidades del enunciado: cliente, operación, producto, tienda, estación, etc.
2. Identifica la tabla central: el hecho o evento que quieres analizar. Define qué representa una fila.
3. Separa las dimensiones (contexto relativamente estable) de los hechos (eventos con fecha y medidas).
4. Añade PK y FK: la PK identifica una fila; la FK apunta a la PK de otra tabla. No hace falta dibujar todos los campos.
5. Relaciona las tablas y añade predicciones, decisiones o alertas cuando sean relevantes. Guarda fecha, versión de modelo y, si procede, run_id.

| Si tienes… | Diseña… | Por qué |
|---|---|---|
| Clientes y operaciones | CLIENTE 1:N OPERACION | Un cliente puede realizar muchas operaciones. |
| Producto y tienda | Ambas dimensiones 1:N VENTA | Cada venta corresponde a un producto y tienda (a nivel de línea). |
| Estaciones y viajes | Dos FK de estación en VIAJE | Una indica origen y otra destino. |
| Estado de un recurso | Tabla de snapshots con fecha | Permite reconstruir el histórico; una estación puede tener muchos estados. |
| Predicciones en varias ejecuciones | MODELO/EJECUCION 1:N PREDICCION | Permite auditar la versión y comparar resultados. |
| Relación N:M | Tabla puente con las dos FK | Evita mezclar múltiples identificadores en un campo. |

## Sintaxis Mermaid

| Código | Significado |
|---|---|
| `erDiagram` | Inicia el diagrama. |
| `A ||--o{ B : tiene` | Cada B pertenece a un A; un A tiene cero o muchos B. |
| `A ||--o| B : genera` | Cada B pertenece a un A; un A tiene cero o un B. |
| `A ||--|| B : corresponde` | Uno a uno obligatorio. |
| `string id PK` | Identificador único. |
| `string id_cliente FK` | Clave foránea. |

## Ejemplo FinTech: detección de fraude

![Modelo entidad-relación FinTech](imagenes/modelo_datos_fintech.png)

```mermaid
erDiagram
    CLIENTE ||--o{ OPERACION : realiza
    DISPOSITIVO ||--o{ OPERACION : registra
    OPERACION ||--o{ SCORE : recibe
    OPERACION ||--o{ ALERTA : genera
    ALERTA ||--o| CASO_FRAUDE : confirma

    CLIENTE {
        string cliente_id PK
        string segmento
    }
    DISPOSITIVO {
        string dispositivo_id PK
        string tipo
    }
    OPERACION {
        string operacion_id PK
        string cliente_id FK
        string dispositivo_id FK
        timestamp event_time
        decimal importe
        string tipo
    }
    SCORE {
        string score_id PK
        string operacion_id FK
        float riesgo
        string version_modelo
        timestamp scored_at
    }
    ALERTA {
        string alerta_id PK
        string operacion_id FK
        int prioridad
        string estado
    }
    CASO_FRAUDE {
        string caso_id PK
        string alerta_id FK
        decimal importe_perdido
        timestamp confirmado
    }
```

**Justificación de examen:** La tabla OPERACION registra una fila por operación y se cruza con CLIENTE y DISPOSITIVO mediante sus claves. SCORE registra cada evaluación, permitiendo conservar distintas versiones del modelo. ALERTA y CASO_FRAUDE permiten auditar las decisiones y recuperar etiquetas de fraude confirmado para evaluar y reentrenar. Se pseudonimizan los identificadores sensibles y se limita el acceso por roles.

**Supuestos de esta simplificación:** toda operación tiene un cliente y dispositivo identificado; una alerta puede confirmar como máximo un caso y cada caso procede de una alerta (FK única). Si no hay dispositivo, usar FK nullable y cardinalidad opcional. Si hay casos con varias operaciones, añadir CASO_OPERACION como tabla puente. La solución oficial es más extensa: distingue cuentas, tarjetas, logins y asociación cliente-dispositivo.

## Adaptación a otros negocios

| Negocio | Dimensiones | Hechos / resultados |
|---|---|---|
| Inventario | PRODUCTO, TIENDA, PROVEEDOR | VENTA, MOVIMIENTO_STOCK, PREVISION, RECOMENDACION |
| Hospital | HOSPITAL, UNIDAD, CAMA | EPISODIO, MOVIMIENTO, OCUPACION, PREVISION, ALERTA |
| Bicicletas | ESTACION, REGION, FECHA_HORA | VIAJE, ESTADO_ESTACION, PREVISION, ACCION |

**Checklist:** PK, FK, cardinalidades, granularidad, fechas, resultados, privacidad si aplica.

Fuente de referencia: solución del profesor de operaciones sospechosas (pregunta 3) y diagramas de los proyectos I–III compartidos en clase. Ejemplo adaptado y simplificado para estudio.
