# ============================================================
# main.py - Punto de Entrada y Ventana Principal
# ============================================================

import sys

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QLabel, QPushButton,
    QRadioButton, QButtonGroup, QTabWidget,
    QSplitter, QMessageBox, QGroupBox, QComboBox, QScrollArea, QFileDialog
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QClipboard

# Importar nuestros módulos (misma carpeta)
from grammar import GrammarEngine, ASTBuilder
from tree_visualizer import TreeCanvas

# ════════════════════════════════════════════════════════════
# CONSTANTES DE ESTILO (PALETA DE COLORES)
# ════════════════════════════════════════════════════════════

_BG_APP      = "#1A1A2E"   # Fondo principal — azul noche muy oscuro
_BG_PANEL    = "#16213E"   # Fondo de paneles — azul marino oscuro
_BG_INPUT    = "#0F3460"   # Fondo de inputs — azul profundo
_ACCENT      = "#E94560"   # Acento principal — rojo coral vibrante
_ACCENT_DARK = "#C73652"   # Acento oscuro — rojo más profundo
_ACCENT_SOFT = "#533483"   # Acento suave — púrpura medio
_BTN_GEN     = "#E94560"   # Botón generar — rojo coral
_BTN_GEN_H   = "#C73652"   # Botón generar hover
_TEXT_DARK   = "#E0E0E0"   # Texto principal — gris claro
_TEXT_MED    = "#A0A0B0"   # Texto secundario — gris medio
_TEXT_LIGHT  = "#606070"   # Texto suave — gris oscuro

_STYLESHEET = f"""
QMainWindow {{
    background-color: {_BG_APP};
}}
QWidget {{
    color: {_TEXT_DARK};
}}
QGroupBox {{
    border: none;
    background-color: {_BG_PANEL};
    margin-top: 15px;
    padding-top: 10px;
    border-radius: 8px;
}}
QGroupBox::title {{
    color: #7B52AB;
    font-weight: bold;
    subcontrol-origin: margin;
    left: 10px;
}}
QTextEdit, QLineEdit {{
    background-color: {_BG_INPUT};
    border: 1px solid {_ACCENT_SOFT};
    border-radius: 5px;
    padding: 6px;
    color: {_TEXT_DARK};
}}
QTextEdit:focus, QLineEdit:focus {{
    border: 1px solid {_ACCENT};
}}
QTabWidget::pane {{
    border: 1px solid {_ACCENT_SOFT};
    background-color: {_BG_PANEL};
    border-radius: 4px;
}}
QTabBar::tab {{
    background-color: {_BG_INPUT};
    color: {_TEXT_DARK};
    padding: 8px 16px;
    border: 1px solid {_ACCENT_SOFT};
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    margin-right: 2px;
}}
QTabBar::tab:selected {{
    background-color: {_ACCENT};
    color: white;
    font-weight: bold;
}}
QRadioButton {{
    font-size: 12px;
    spacing: 8px;
    background-color: {_BG_INPUT};
    border: 1px solid {_ACCENT_SOFT};
    border-radius: 4px;
    padding: 5px;
}}
QRadioButton:checked {{
    background-color: {_ACCENT_SOFT};
    border: 1px solid {_ACCENT};
}}
QComboBox {{
    background-color: {_BG_INPUT};
    border: 1px solid {_ACCENT_SOFT};
    border-radius: 4px;
    padding: 5px;
    color: {_TEXT_DARK};
}}
QScrollBar:vertical {{
    border: none;
    background: {_BG_APP};
    width: 6px;
    margin: 0px;
}}
QScrollBar::handle:vertical {{
    background: {_ACCENT_SOFT};
    border-radius: 3px;
    min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
QScrollBar:horizontal {{
    border: none;
    background: {_BG_APP};
    height: 6px;
    margin: 0px;
}}
QScrollBar::handle:horizontal {{
    background: {_ACCENT_SOFT};
    border-radius: 3px;
    min-width: 20px;
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0px;
}}
"""

class BotonPulso(QPushButton):
    """Botón con animación de pulso usando QTimer."""
    def __init__(self, text):
        super().__init__(text)
        self.setCursor(Qt.PointingHandCursor)
        self.timer = QTimer()
        self.timer.timeout.connect(self._tick)
        self.pulse_state = False
        self._text_original = text
        self._aplicar_estilo_normal()

    def _aplicar_estilo_normal(self):
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {_BTN_GEN};
                color: white;
                font-weight: bold;
                border-radius: 10px;
                padding: 10px 20px;
            }}
            QPushButton:hover {{
                background-color: {_BTN_GEN_H};
            }}
            QPushButton:disabled {{
                background-color: {_ACCENT_SOFT};
                color: #A0A0B0;
            }}
        """)

    def iniciar_pulso(self):
        self.setEnabled(False)
        self.setText("⏳ Calculando...")
        self.timer.start(500)

    def detener_pulso(self):
        self.timer.stop()
        self.setEnabled(True)
        self.setText(self._text_original)
        self._aplicar_estilo_normal()

    def _tick(self):
        self.pulse_state = not self.pulse_state
        if self.pulse_state:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: {_BTN_GEN_H};
                    color: white; font-weight: bold; border-radius: 10px; padding: 10px 20px;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: {_BTN_GEN};
                    color: white; font-weight: bold; border-radius: 10px; padding: 10px 20px;
                }}
            """)

# ════════════════════════════════════════════════════════════
# CLASE: MainWindow (Ventana Principal)
# ════════════════════════════════════════════════════════════

class MainWindow(QMainWindow):
    """
    Ventana principal de la aplicación.
    """

    EXAMPLE_GRAMMAR = (
        "E -> E '+' T | E '-' T | T\n"
        "T -> T '*' F | T '/' F | F\n"
        "F -> '(' E ')' | 'a' | 'b' | 'c' | 'n'",
        "a + b * c"
    )

    def __init__(self):
        super().__init__()
        self._engine = GrammarEngine()
        self._ast_builder = ASTBuilder()
        self._configurar_ventana()
        self._construir_ui()

        # Load default grammar
        self._grammar_input.setPlainText(self.EXAMPLE_GRAMMAR[0])
        self._expression_input.setText(self.EXAMPLE_GRAMMAR[1])

    def _configurar_ventana(self):
        self.setWindowTitle("Generador de Árboles Sintácticos")
        self.setMinimumSize(1100, 700)
        self.setStyleSheet(_STYLESHEET)

    def _construir_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        main_layout.addWidget(self._construir_header())
        main_layout.addWidget(self._construir_barra_control())
        
        # Spacer
        line = QWidget()
        line.setFixedHeight(1)
        line.setStyleSheet(f"background-color: {_ACCENT_SOFT};")
        main_layout.addWidget(line)

        main_layout.addWidget(self._construir_zona_central(), 1)

        # Status Bar
        self.statusBar().setStyleSheet(f"background-color: {_BG_APP}; color: {_TEXT_MED};")
        self.statusBar().showMessage("Listo")

    def _construir_header(self) -> QWidget:
        header = QWidget()
        header.setStyleSheet(f"background-color: {_BG_PANEL}; border-bottom: 2px solid {_ACCENT};")
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 10, 20, 10)

        title = QLabel("Generador de Árboles Sintácticos")
        title.setStyleSheet(f"color: white; font-size: 18px; font-weight: bold; border: none;")
        layout.addWidget(title)

        layout.addStretch()

        self._status_indicator = QLabel("● Listo")
        self._status_indicator.setStyleSheet(f"color: #4CAF50; font-weight: bold; border: none;")
        layout.addWidget(self._status_indicator)

        return header

    def _construir_barra_control(self) -> QWidget:
        bar = QWidget()
        bar.setStyleSheet(f"background-color: {_BG_APP};")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Label estático para expresiones aritméticas en lugar de ComboBox
        self._example_label = QLabel("Expresiones Aritméticas")
        self._example_label.setStyleSheet(f"background-color: {_BG_INPUT}; color: {_TEXT_DARK}; border: 1px solid {_ACCENT_SOFT}; border-radius: 4px; padding: 5px 10px; font-weight: bold;")
        layout.addWidget(self._example_label)

        # Botón cargar archivo
        btn_cargar = QPushButton("📁 Cargar Gramática")
        btn_cargar.setStyleSheet(f"background-color: {_BG_INPUT}; color: white; border: 1px solid {_ACCENT_SOFT}; border-radius: 4px; padding: 6px 12px;")
        btn_cargar.clicked.connect(self._cargar_archivo)
        layout.addWidget(btn_cargar)

        # Expression Input
        self._expression_input = QLineEdit()
        self._expression_input.setPlaceholderText("ej: ( 5 * x ) + y — tokens separados por espacios")
        self._expression_input.setFont(QFont("Consolas", 11))
        layout.addWidget(self._expression_input, 1)

        # Help button
        btn_help = QPushButton("❓")
        btn_help.setToolTip("Ingrese la expresión a evaluar, separando los tokens por espacios.")
        btn_help.setStyleSheet(f"background-color: transparent; color: {_TEXT_MED}; font-weight: bold; border: none; font-size: 16px;")
        layout.addWidget(btn_help)

        # Radio buttons
        self._left_radio = QRadioButton("Izquierda")
        self._right_radio = QRadioButton("Derecha")
        self._left_radio.setChecked(True)
        self._deriv_group = QButtonGroup()
        self._deriv_group.addButton(self._left_radio)
        self._deriv_group.addButton(self._right_radio)
        layout.addWidget(self._left_radio)
        layout.addWidget(self._right_radio)

        # Generate button
        self._generate_btn = BotonPulso("🚀 Generar")
        self._generate_btn.clicked.connect(self._generar_derivacion)
        layout.addWidget(self._generate_btn)

        return bar

    def _construir_zona_central(self) -> QWidget:
        panel = QWidget()
        panel.setStyleSheet(f"background-color: {_BG_APP};")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(15, 10, 15, 15)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setStyleSheet(f"QSplitter::handle {{ background-color: {_ACCENT_SOFT}; width: 2px; }}")

        # Zona Central Izquierda: Gramática y Pasos
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 10, 0)
        
        # Grammar Input Group
        grammar_group = QGroupBox("📝 Gramática (formato BNF)")
        grammar_layout = QVBoxLayout(grammar_group)
        self._grammar_input = QTextEdit()
        self._grammar_input.setFont(QFont("Consolas", 11))
        grammar_layout.addWidget(self._grammar_input)
        left_layout.addWidget(grammar_group, 1)

        # Steps Panel Group
        steps_group = QGroupBox("📋 Pasos de la Derivación")
        steps_layout = QVBoxLayout(steps_group)
        
        btn_copy = QPushButton("📋 Copiar")
        btn_copy.setToolTip("Copiar pasos al portapapeles")
        btn_copy.setStyleSheet(f"background-color: {_BG_INPUT}; color: white; border-radius: 4px; padding: 4px; border: 1px solid {_ACCENT_SOFT}; max-width: 60px;")
        btn_copy.clicked.connect(self._copiar_pasos)
        steps_layout.addWidget(btn_copy, 0, Qt.AlignRight)

        self._derivation_output = QTextEdit()
        self._derivation_output.setReadOnly(True)
        self._derivation_output.setFont(QFont("Consolas", 10))
        steps_layout.addWidget(self._derivation_output)
        left_layout.addWidget(steps_group, 2)

        splitter.addWidget(left_panel)

        # Zona Central Derecha: Árboles separados por Splitter
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(10, 0, 0, 0)

        trees_splitter = QSplitter(Qt.Horizontal)
        trees_splitter.setStyleSheet(f"QSplitter::handle {{ background-color: {_ACCENT_SOFT}; width: 4px; border-radius: 2px; }}")

        # Árbol de Derivación
        deriv_group = QGroupBox("🌳 Árbol de Derivación")
        deriv_layout = QVBoxLayout(deriv_group)
        scroll_tree = QScrollArea()
        scroll_tree.setWidgetResizable(True)
        self._tree_canvas = TreeCanvas()
        scroll_tree.setWidget(self._tree_canvas)
        deriv_layout.addWidget(scroll_tree)
        trees_splitter.addWidget(deriv_group)

        # Árbol Sintáctico Abstracto
        ast_group = QGroupBox("✨ Árbol Sintáctico Abstracto")
        ast_layout = QVBoxLayout(ast_group)
        scroll_ast = QScrollArea()
        scroll_ast.setWidgetResizable(True)
        self._ast_canvas = TreeCanvas()
        scroll_ast.setWidget(self._ast_canvas)
        ast_layout.addWidget(scroll_ast)
        trees_splitter.addWidget(ast_group)

        trees_splitter.setSizes([500, 500])
        right_layout.addWidget(trees_splitter)
        splitter.addWidget(right_panel)

        splitter.setSizes([330, 770]) # 30% / 70%
        layout.addWidget(splitter)
        return panel

    def _cargar_archivo(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Cargar Gramática", "", "Text Files (*.txt);;All Files (*)")
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    self._grammar_input.setPlainText(f.read())
            except Exception as e:
                self._mostrar_error(f"Error al cargar archivo: {e}")

    def _generar_derivacion(self):
        grammar_text = self._grammar_input.toPlainText().strip()
        expression = self._expression_input.text().strip()

        if not grammar_text or not expression:
            self._mostrar_error("Por favor, ingrese una gramática y una expresión objetivo.")
            return

        self._generate_btn.iniciar_pulso()
        self._status_indicator.setText("⏳ Calculando...")
        self._status_indicator.setStyleSheet(f"color: {_ACCENT}; font-weight: bold; border: none;")
        self.statusBar().showMessage("Calculando derivación y árboles...")

        # Para simular la espera solicitada en el prompt y no bloquear UI, usamos un pequeño retraso
        QTimer.singleShot(100, lambda: self._ejecutar_procesamiento(grammar_text, expression))

    def _ejecutar_procesamiento(self, grammar_text: str, expression: str):
        try:
            self._engine.parse_grammar(grammar_text)
            parse_tree = self._engine.get_parse_tree(expression)
            
            direction = "left" if self._left_radio.isChecked() else "right"
            steps = self._engine.get_derivation_steps(parse_tree, direction)
            ast_root = self._ast_builder.build_ast(parse_tree)

            self._mostrar_resultados(steps, parse_tree, ast_root, direction)

        except ValueError as e:
            self._mostrar_error(str(e))
        except Exception as e:
            self._mostrar_error(f"Error inesperado: {e}")
        finally:
            self._generate_btn.detener_pulso()
            self._status_indicator.setText("● Listo")
            self._status_indicator.setStyleSheet("color: #4CAF50; font-weight: bold; border: none;")
            self.statusBar().showMessage("Listo")

    def _mostrar_resultados(self, pasos: list, parse_tree, ast_root, direction: str):
        # Mostrar pasos
        direction_name = "IZQUIERDA" if direction == "left" else "DERECHA"
        lines = [f"═══ DERIVACIÓN POR LA {direction_name} ═══\n", f"Total de pasos: {len(pasos) - 1}\n", "─" * 40 + "\n"]
        for i, step in enumerate(pasos):
            lines.append(f"  {step}" if i == 0 else f"⇒ {step}")
        lines.append("\n" + "─" * 40)
        lines.append(f"\nResultado final: {pasos[-1]}")
        self._derivation_output.setPlainText("\n".join(lines))

        # Dibujar árboles
        self._tree_canvas.draw_nltk_tree(parse_tree, title=f"Árbol de Derivación")
        self._ast_canvas.draw_ast(ast_root, title="Árbol Sintáctico Abstracto")

    def _mostrar_error(self, mensaje: str):
        QMessageBox.critical(self, "Error", mensaje)

    def _copiar_pasos(self):
        text = self._derivation_output.toPlainText()
        if text:
            QApplication.clipboard().setText(text)
            self.statusBar().showMessage("Pasos copiados al portapapeles.", 3000)

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
