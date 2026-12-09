# **API con Flask y modelo de ML o DL**

El objetivo de este proyecto es que cada grupo desarrolle una **API en Flask** que incorpore un **modelo de Machine Learning o Deep Learning**, y que finalmente se despliegue en un entorno accesible públicamente, de forma gratuita.

El despliegue puede hacerse en **Render** (dockerizada o no),  **PythonAnywhere** o **AWS EC2**, según lo que cada equipo prefiera.
Lo más sencillo es **Render** o **PythonAnywhere**. Apóyate en la IA para conseguirlo. 

La idea es que se construya un servicio sencillo pero funcional: una API que reciba datos, los procese con un modelo y devuelva una predicción. No se busca complejidad extrema, sino que seáis capaces de recorrer el ciclo completo: desarrollo, integración del modelo y despliegue.

El proyecto cubre la creación de una aplicación en Flask y el despliegue, así como el uso de **git** para trabajar en grupo.

---

# Requisitos del proyecto

### Backend Flask
- Crear una API REST con al menos tres rutas:
  - Una ruta de estado del servicio (`/health`)
  - Una ruta con parámetros en el **path**
  - Una ruta con parámetros en la **query**
  - Una ruta que reciba datos en el **cuerpo** (JSON)  
- Manejo básico de errores y respuestas claras

### Modelo de ML o DL
- Puede ser un modelo entrenado por vosotros o uno preentrenado (por ejemplo, de `sklearn` o un modelo ligero de Keras)
- Debe cargarse al iniciar la aplicación y usarse dentro de un endpoint

### Despliegue
- Elegir una de estas plataformas: 
  - **Render**  
  - **PythonAnywhere**  
  - **AWS EC2** 
- La API debe quedar accesible mediante una URL pública. No uséis datos privados ni sensibles.

### Entregables
- Nombres y apellidos de los integrantes del equipo
- Repositorio con el código
- Archivo `requirements.txt` (usad un entorno virtual)
- Instrucciones para ejecutar el proyecto en local: un documento con todos los pasos que se deben seguir desde cero hasta tener desplegada la aplicación. Debéis explicarlo paso a paso de forma detallada (versión larga, no resumen)
- URL del servicio desplegado. El día de la presentación **debe** estar activo. Grabaos en vídeo, porque los planes gratuitos pueden tardar en cargar
- Ejemplos de peticiones y respuestas
- Breve documentación técnica (resumen)
- Presentación que se utilizará el **miércoles 9 de diciembre por la mañana**. La presentación deberá durar un máximo de 10 minutos de presentación y 5 de preguntas. A los 8 minutos se avisará de que quedan 2. Queremos ver de forma resumida los pasos de vuestro diseño (rutas y endpoints) y despliegue.

### GIT

- Un documento detallado (no resumen) donde se muetre cómo se ha trabajado con repositorios de GitHub, con al menos **ramas**, **commits** y **pull requests**.