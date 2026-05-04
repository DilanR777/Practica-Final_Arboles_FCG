# 🌳 Generador de Árboles de Derivación y AST

> Aplicación con interfaz gráfica para el estudio de gramáticas libres de contexto (CFG), árboles de derivación y árboles de sintaxis abstracta (AST).

---

## 📋 Información del Proyecto

| 🏷️ Campo | 📌 Detalle |
|:---|:---|
| 📚 **Materia** | ST0244 - Lenguajes de Programación y Paradigmas de Computación |
| 🏫 **Universidad** | EAFIT - Escuela de Ciencias Aplicadas e Ingeniería |
| 👨‍🏫 **Profesor** | Alexander Narváez Berrío |
| 📝 **Práctica** | III - Generador de Árboles de Derivación y AST |
| 📅 **Fecha** | Mayo 2026 |

---

## 👥 Integrantes

| # | 👤 Nombre Completo |
|:---:|:---|
| 1 | **Dilan Acevedo Rivera** |

---

## 🛠️ Tecnologías Utilizadas

| 🔧 Componente | 📌 Detalle |
|:---|:---|
| 💻 **Lenguaje** | Python |
| 🔢 **Versión** | 3.14.4 |
| 🖥️ **IDE** | Visual Studio Code (VS Code) |
| 📦 **Librerías** | PyQt5, NLTK, Matplotlib |

---

## 📖 Descripción

Aplicación con interfaz gráfica que permite:

1. 📝 **Definir una gramática libre de contexto** en formato BNF
2. 🎯 **Ingresar una expresión objetivo** para derivar
3. 🔄 **Generar la derivación paso a paso** (izquierda o derecha)
4. 🌳 **Visualizar el árbol de derivación** con expansiones gráficas
5. 🔷 **Visualizar el AST** (versión simplificada del árbol)

---

## 🚀 Instalación y Ejecución

### 📋 Requisitos previos

- ✅ Python 3.10 o superior instalado

### 📦 Instalar dependencias

```bash
pip install PyQt5 nltk matplotlib
```

### ▶️ Ejecutar la aplicación

```bash
python main.py
```

---

## 📁 Estructura del Proyecto

```
📂 CFG_Generator/
├── 🐍 main.py              → Punto de entrada + Ventana principal (GUI)
├── 🐍 grammar.py           → Motor de gramáticas + Constructor de AST
├── 🐍 tree_visualizer.py   → Visualizador de árboles (matplotlib + PyQt5)
└── 📄 README.md             → Este archivo
```

| 📄 Archivo | 🎯 Responsabilidad |
|:---|:---|
| `main.py` | Interfaz gráfica completa (PyQt5) + punto de entrada |
| `grammar.py` | Parseo de gramáticas, derivaciones, y construcción del AST |
| `tree_visualizer.py` | Renderizado visual de árboles con matplotlib |

---

## 🏗️ Paradigma Orientado a Objetos

El proyecto aplica el paradigma **POO** con las siguientes clases:

| 🔷 Clase | 📦 Archivo | 🎯 Responsabilidad |
|:---|:---|:---|
| `GrammarEngine` | `grammar.py` | Parseo y derivación de gramáticas |
| `ASTBuilder` | `grammar.py` | Transformación del árbol de derivación a AST |
| `ASTNode` | `grammar.py` | Representación de un nodo del AST |
| `MainWindow` | `main.py` | Ventana principal (hereda de `QMainWindow`) |
| `TreeCanvas` | `tree_visualizer.py` | Widget de visualización (hereda de `FigureCanvasQTAgg`) |

### 🔑 Principios POO aplicados:

- **🔒 Encapsulamiento**: Atributos privados con prefijo `_`
- **🧬 Herencia**: `MainWindow → QMainWindow`, `TreeCanvas → FigureCanvasQTAgg`
- **🧩 Composición**: `MainWindow` contiene instancias de `GrammarEngine`, `ASTBuilder` y `TreeCanvas`
- **🔄 Polimorfismo**: `TreeCanvas` dibuja tanto árboles NLTK como AST con el mismo método de renderizado

---

## 🎮 Gramáticas de Ejemplo Incluidas

La aplicación viene con 3 gramáticas precargadas:

| # | 📝 Gramática | 🎯 Expresión de prueba |
|:---:|:---|:---|
| 1 | Oraciones en inglés | `the dog saw a cat` |
| 2 | Expresiones aritméticas | `a + b * c` |
| 3 | Expresiones simples | `a a b b` |
