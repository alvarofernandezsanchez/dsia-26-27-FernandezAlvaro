
# Declaración de uso de inteligencia artificial

## 1. Identificación del proyecto

- **Proyecto:** DIVISAS.AI — Proyecto III.
- **Autor:** Álvaro Fernández Sánchez.
- **Titulación:** Máster Universitario en Inteligencia Artificial Aplicada.
- **Universidad:** Universidad Pontificia Comillas — ICAI.
- **Curso académico:** 2026/2027.

## 2. Herramientas utilizadas

Durante el desarrollo del proyecto se ha utilizado ChatGPT, de OpenAI, como herramienta de asistencia técnica, generación de código, revisión y documentación.

Asimismo, la aplicación integra servicios de inteligencia artificial generativa de NVIDIA y OpenAI para la elaboración automatizada de informes financieros.

Se distingue entre el uso de inteligencia artificial como herramienta de asistencia durante el desarrollo y su integración como componente funcional de la aplicación.

## 3. Uso de IA durante el desarrollo

ChatGPT se ha utilizado como apoyo en las siguientes tareas:

### Arquitectura y desarrollo

- Diseño y organización de la arquitectura.
- Generación, modificación y revisión de código Python.
- Separación de responsabilidades entre módulos.
- Integración de APIs externas.
- Procesamiento y validación de datos.
- Configuración mediante variables de entorno.
- Resolución de errores y depuración.

### Machine Learning

- Implementación de modelos Random Forest.
- Reformulación del problema predictivo mediante diferencias entre cotizaciones consecutivas.
- Preparación de variables temporales.
- Diseño de la separación cronológica entre entrenamiento y evaluación.
- Prevención de fugas de información temporal.
- Implementación del baseline de persistencia.
- Cálculo e interpretación de métricas MAE y RMSE.
- Evaluación individual de los modelos por par de divisas.

### Inteligencia artificial generativa

- Diseño de una interfaz común para proveedores de IA.
- Implementación del protocolo AIProvider.
- Implementación del contrato tipado AIResponse.
- Definición de excepciones específicas.
- Integración de NVIDIA y OpenAI.
- Diseño del proveedor mock.
- Elaboración de instrucciones para la generación de informes.
- Integración de estadísticas, predicciones y métricas de evaluación.

### Interfaz, despliegue y calidad

- Desarrollo de la interfaz mediante Streamlit y Plotly.
- Elaboración y actualización de pruebas automatizadas.
- Simulación de respuestas y errores de proveedores externos.
- Configuración de Docker y GitHub Actions.
- Configuración del despliegue en Render.
- Implementación de mecanismos básicos de monitorización y seguridad.
- Elaboración de documentación técnica y material de presentación.

Las herramientas de inteligencia artificial han generado propuestas de código y documentación que se han incorporado de forma iterativa al proyecto.

## 4. Uso de IA dentro de la aplicación

DIVISAS.AI incorpora un módulo de inteligencia artificial generativa que interpreta resultados previamente calculados y genera informes en lenguaje natural.

### Modos de funcionamiento

- **Modo mock:** generación determinista de informes sin dependencia de proveedores externos de IA.
- **Modo real:** generación de informes mediante proveedores externos, con acceso protegido mediante contraseña en el despliegue público.

El modo mock permite reproducir el funcionamiento del sistema sin credenciales externas ni consumo de servicios de pago.

### Información proporcionada al servicio de IA

El servicio recibe tres conjuntos de información:

1. Estadísticas históricas de las cotizaciones.
2. Predicciones generadas mediante Random Forest.
3. Métricas históricas de evaluación frente al baseline.

Los informes interpretan la evolución de las cotizaciones, las variaciones estimadas, el rendimiento de los modelos y sus limitaciones.

La inteligencia artificial generativa no realiza las predicciones numéricas de cotizaciones. Estas se obtienen mediante modelos Random Forest implementados con Scikit-learn.

Tampoco se delega en el modelo generativo el cálculo de las métricas de evaluación.

### Arquitectura de integración

La aplicación utiliza una interfaz común para los proveedores NVIDIA, OpenAI y mock.

Todos los proveedores devuelven un contrato de respuesta tipado que contiene:

- Contenido del informe.
- Proveedor utilizado.
- Modelo utilizado.
- Modo de ejecución.

La arquitectura incorpora gestión explícita de errores, timeout y reintentos controlados en las comunicaciones externas.

## 5. Supervisión y validación humana

Las propuestas generadas mediante inteligencia artificial se han incorporado de forma iterativa, realizando comprobaciones funcionales durante el desarrollo.

La validación del proyecto incluye:

- Ejecución local de la aplicación.
- Pruebas automatizadas mediante Pytest.
- Comprobaciones de calidad mediante Ruff.
- Pruebas de funcionamiento mediante Docker durante el desarrollo.
- Evaluación cuantitativa del modelo predictivo.
- Comparación individual de los modelos frente al baseline.
- Comprobaciones del despliegue web.
- Revisión de los resultados generados por el servicio de IA.

Las pruebas automatizadas de los proveedores externos utilizan respuestas simuladas, evitando el consumo de servicios de pago y permitiendo reproducir escenarios de error.

### Transparencia de los resultados

La reformulación del problema predictivo permite obtener una mejora aproximada del 1,23 % en el MAE agregado respecto al baseline.

Sin embargo, Random Forest únicamente supera al baseline en 3 de los 13 pares de divisas evaluados.

Estos resultados se presentan de forma transparente, sin ocultar los casos en los que el modelo obtiene un rendimiento inferior.

La mejora agregada no implica que el modelo sea sistemáticamente superior al baseline ni garantiza resultados futuros.

El autor asume la responsabilidad sobre el código, las decisiones técnicas y el resultado final entregado.

## 6. Seguridad y uso responsable

Las credenciales de los proveedores externos se gestionan mediante variables de entorno y no se incluyen en el código fuente.

Se proporciona una plantilla `.env.example` sin credenciales reales para facilitar la reproducción del proyecto.

El acceso al modo real de inteligencia artificial en el despliegue público está protegido mediante contraseña.

Los proveedores externos reciben estadísticas financieras, predicciones y métricas de evaluación necesarias para elaborar los informes.

Las instrucciones proporcionadas a los modelos generativos incluyen restricciones orientadas a:

- Evitar la generación de cifras inventadas.
- Diferenciar observaciones históricas y predicciones futuras.
- Evitar atribuciones causales injustificadas.
- Interpretar correctamente las métricas de evaluación.
- Reconocer las limitaciones de los modelos.
- Evitar recomendaciones de inversión.

Estas restricciones no garantizan la ausencia de errores o alucinaciones en los informes generados.

La aplicación tiene una finalidad académica y experimental y no proporciona asesoramiento financiero.

## 7. Referencias

- OpenAI — ChatGPT: https://chatgpt.com/
- OpenAI — API Documentation: https://platform.openai.com/docs/
- NVIDIA — API Catalog: https://build.nvidia.com/

La inteligencia artificial se ha utilizado como herramienta de asistencia al desarrollo y como componente funcional de la aplicación, manteniendo la responsabilidad y supervisión humana sobre el proyecto.
