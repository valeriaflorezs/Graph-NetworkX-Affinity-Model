# 🔗 Graph NetworkX: Modelado y Visualización de Afinidad por Género

[English](README.md) · **Español**

Este proyecto es una aplicación de escritorio desarrollada en Python (`tkinter`) cuyo objetivo principal es demostrar la implementación de la **Teoría de Grafos** para el modelado de la afinidad de un usuario en un sistema de recomendación de películas.

El núcleo técnico reside en la construcción y visualización de un **Grafo Bipartito Ponderado** utilizando la librería `NetworkX`.

---

## ✨ Conceptos de Ciencia de Datos Demostrados

| Componente | Tecnología | Valor Algorítmico / DS |
| :--- | :--- | :--- |
| **Modelado de Datos** | **Pandas DataFrame** | Creación y manipulación de la **Matriz de Afinidad Usuario-Género** (la representación tabular del grafo bipartito). |
| **Teoría de Grafos** | **NetworkX, Matplotlib** | Construcción de un **Grafo de Preferencias** donde los pesos de las aristas representan la fuerza de la afinidad del usuario con cada género. |
| **Interacción** | **Tkinter (GUI)** | Implementación del patrón "Swipe" (arrastrar) para recolectar datos de afinidad en tiempo real. |
| **API/Datos** | **TMDB API** | Integración de servicios web externos para obtener datos de películas (títulos, pósters, géneros). |
| **Visualización** | **Matplotlib** | Generación de la visualización del grafo que permite inspeccionar las preferencias ponderadas del usuario. |

## ⚙️ Flujo del Modelo

1.  **Entrada:** El usuario interactúa con la interfaz (UI) y desliza las películas con "Me gusta".
2.  **Ponderación:** Por cada "Me gusta", la matriz de afinidad (Pandas DataFrame) incrementa el peso del género asociado.
3.  **Visualización:** Una vez finalizada la recolección, se utiliza **NetworkX** para renderizar un grafo donde el nodo central es el `Usuario`, conectado a los nodos `Género`, con el grosor de las aristas reflejando las preferencias ponderadas.

## 💻 Requisitos y Ejecución

* **Lenguaje:** Python 3.x
* **Librerías Clave:** `tkinter`, `requests`, `pandas`, `matplotlib`, `networkx`, `Pillow` (PIL).
* **Entorno:** Aplicación de escritorio.

### Ejecución Local

```bash
# Instalar dependencias
pip install requests pandas matplotlib networkx pillow

# Configurar tu API key de TMDB (PowerShell: $env:TMDB_API_KEY="...")
export TMDB_API_KEY=tu_api_key_de_tmdb

# Ejecutar el script 
python main.py
```
##  💡 Nota del Desarrollador (Conexión con otros proyectos)
Este proyecto valida la Fase 1 (Modelado de Grafos) de mi trabajo en sistemas de recomendación. La lógica de la matriz de afinidad y visualización es el paso base para mi proyecto más avanzado de inferencia:
[Swipe & Watch (ML)](https://github.com/valeriaflorezs/Swipe-Watch): Donde esta lógica de afinidad se combinó con el algoritmo k-Nearest Neighbors (k-NN) para la clasificación y predicción de nuevas películas.
