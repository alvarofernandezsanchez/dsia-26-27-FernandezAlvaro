# Declaración de uso de inteligencia artificial

## 1. Identificación del proyecto

- **Proyecto:** DIVISAS.AI — Proyecto III.
- **Autor:** Álvaro Fernández Sánchez.
- **Titulación:** Máster Universitario en Inteligencia Artificial Aplicada.
- **Universidad:** Universidad Pontificia Comillas — ICAI.
- **Curso académico:** 2026/2027.

## 2. Herramientas utilizadas

Durante el desarrollo del proyecto se ha utilizado ChatGPT, de OpenAI, como herramienta de asistencia técnica.

Asimismo, la aplicación integra servicios de inteligencia artificial generativa de NVIDIA y OpenAI para la elaboración automatizada de informes financieros.

## 3. Uso de IA durante el desarrollo

ChatGPT se ha utilizado como apoyo en las siguientes tareas:

- Diseño y organización de la arquitectura.
- Desarrollo y revisión de código Python.
- Integración de APIs externas.
- Procesamiento y validación de datos.
- Implementación de modelos de Machine Learning.
- Desarrollo de la interfaz mediante Streamlit y Plotly.
- Resolución de errores y depuración.
- Elaboración y actualización de pruebas automatizadas.
- Configuración de Docker y GitHub Actions.
- Configuración del despliegue en Render.
- Implementación de mecanismos básicos de monitorización y seguridad.
- Elaboración de documentación técnica.

## 4. Uso de IA dentro de la aplicación

DIVISAS.AI incorpora un módulo de inteligencia artificial generativa que interpreta métricas financieras previamente calculadas y genera informes en lenguaje natural.

La aplicación dispone de dos modos de funcionamiento:

- **Modo mock:** generación simulada de informes sin dependencia de proveedores externos de IA.
- **Modo real:** generación de informes mediante proveedores externos, con acceso protegido mediante contraseña.

La inteligencia artificial generativa no realiza las predicciones numéricas de cotizaciones. Estas se obtienen mediante modelos Random Forest implementados con Scikit-learn.

## 5. Supervisión y validación humana

Las propuestas generadas mediante inteligencia artificial se han incorporado de forma iterativa, realizando comprobaciones funcionales durante el desarrollo.

La validación del proyecto incluye:

- Ejecución local de la aplicación.
- Pruebas automatizadas mediante Pytest.
- Comprobaciones de calidad mediante Ruff.
- Pruebas de funcionamiento mediante Docker.
- Evaluación cuantitativa del modelo predictivo.
- Comprobación del despliegue web.

Los resultados del modelo se presentan de forma transparente, incluyendo aquellos casos en los que no supera al baseline.

El autor asume la responsabilidad sobre el código, las decisiones técnicas y el resultado final entregado.

## 6. Seguridad y uso responsable

Las credenciales de los proveedores externos se gestionan mediante variables de entorno y no se incluyen en el código fuente.

Los informes generados pueden contener errores y deben interpretarse teniendo en cuenta las limitaciones de los modelos utilizados.

La aplicación tiene una finalidad académica y experimental y no proporciona asesoramiento financiero.

## 7. Referencias

- OpenAI — ChatGPT: https://chatgpt.com/
- OpenAI — API Documentation: https://platform.openai.com/docs/
- NVIDIA — API Catalog: https://build.nvidia.com/

La inteligencia artificial se ha utilizado como herramienta de asistencia al desarrollo y como componente funcional de la aplicación, manteniendo la responsabilidad y supervisión humana sobre el proyecto.