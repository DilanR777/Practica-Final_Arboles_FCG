# ============================================================
# grammar.py - Motor de Gramáticas y Constructor de AST
# ============================================================
# Este archivo contiene toda la lógica de negocio del programa:
#
#   1. GrammarEngine: Parsea gramáticas BNF, genera árboles de
#      derivación con ChartParser, y reconstruye derivaciones
#      paso a paso (izquierda o derecha).
#
#   2. ASTNode: Representa un nodo del Árbol de Sintaxis Abstracta.
#
#   3. ASTBuilder: Transforma un árbol de derivación en un AST
#      simplificado eliminando nodos redundantes.
#
# CONCEPTOS CLAVE (para la sustentación):
# ─────────────────────────────────────────
# - CFG (Context-Free Grammar): gramática donde cada producción
#   tiene un solo no-terminal en el lado izquierdo.
#   Ejemplo: S -> NP VP (S se expande en NP seguido de VP)
#
# - ChartParser: analizador sintáctico basado en programación
#   dinámica. Es más eficiente que el Recursive Descent Parser
#   porque almacena resultados parciales y evita recalcular.
#
# - Derivación izquierda: en cada paso se expande el no-terminal
#   más a la IZQUIERDA de la forma sentencial.
#
# - Derivación derecha: en cada paso se expande el no-terminal
#   más a la DERECHA de la forma sentencial.
#
# - AST vs Árbol de Derivación: el árbol de derivación muestra
#   TODOS los pasos gramaticales; el AST muestra solo la
#   ESTRUCTURA ESENCIAL (lo que usan los compiladores internamente).
# ============================================================

from nltk import CFG
from nltk.parse.chart import ChartParser


# ════════════════════════════════════════════════════════════
# CLASE: GrammarEngine
# ════════════════════════════════════════════════════════════

class GrammarEngine:
    """
    Motor principal para el manejo de gramáticas libres de contexto.

    Utiliza NLTK internamente para parsear gramáticas y generar
    árboles de derivación. Luego reconstruye las derivaciones
    paso a paso a partir del árbol obtenido.

    Principios POO aplicados:
    - Encapsulamiento: _grammar y _parser son privados.
    - Responsabilidad única: solo maneja gramáticas y derivaciones.
    """

    def __init__(self):
        """Inicializa el motor sin gramática cargada."""
        self._grammar = None   # Objeto nltk.CFG (privado)
        self._parser = None    # Objeto ChartParser (privado)

    # ────────────────────────────────────────────────────────
    # Parsear la gramática ingresada por el usuario
    # ────────────────────────────────────────────────────────
    def parse_grammar(self, grammar_text: str):
        """
        Convierte un texto en formato BNF a un objeto CFG de NLTK
        y crea el parser asociado.

        Formato esperado (ejemplo):
            S -> NP VP
            NP -> Det N
            VP -> V NP
            Det -> 'the' | 'a'
            N -> 'dog' | 'cat'
            V -> 'saw'

        IMPORTANTE: Los terminales deben ir entre comillas simples.

        Args:
            grammar_text: Cadena con las reglas de producción.

        Raises:
            ValueError: Si la gramática tiene formato inválido.
        """
        try:
            self._grammar = CFG.fromstring(grammar_text)
            self._parser = ChartParser(self._grammar)
        except Exception as e:
            raise ValueError(f"Error al parsear la gramática: {e}")

    @property
    def grammar(self):
        """Retorna el objeto CFG de NLTK (solo lectura)."""
        return self._grammar

    # ────────────────────────────────────────────────────────
    # Obtener el árbol de derivación (parse tree)
    # ────────────────────────────────────────────────────────
    def get_parse_tree(self, expression: str):
        """
        Usa ChartParser para obtener el árbol de derivación
        de una expresión dada según la gramática cargada.

        Incorpora INYECCIÓN LÉXICA DINÁMICA: permite que el usuario
        escriba números (ej. 42, 3.14) o letras/variables (ej. x, var)
        sin tener que definirlos explícitamente en la gramática.
        """
        if self._parser is None:
            raise ValueError("Primero debe definir una gramática.")

        tokens = expression.strip().split()

        # --- INYECCIÓN LÉXICA DINÁMICA ---
        # Buscamos en la gramática qué No-Terminal genera 'n' (para números)
        # o 'a','b','c' (para letras/variables).
        known_terminals = set()
        nt_for_numbers = None
        nt_for_letters = None

        for prod in self._grammar.productions():
            for sym in prod.rhs():
                if isinstance(sym, str):
                    known_terminals.add(sym)
            # Si una producción es de la forma LHS -> 'n' o LHS -> 'a'
            if len(prod.rhs()) == 1 and isinstance(prod.rhs()[0], str):
                val = prod.rhs()[0]
                if val == 'n':
                    nt_for_numbers = prod.lhs()
                elif val in ('a', 'b', 'c'):
                    nt_for_letters = prod.lhs()

        if not nt_for_letters: nt_for_letters = nt_for_numbers
        if not nt_for_numbers: nt_for_numbers = nt_for_letters

        # Agregamos los tokens nuevos a la gramática al vuelo
        new_prods = list(self._grammar.productions())
        added = False

        from nltk.grammar import Production
        for t in tokens:
            if t not in known_terminals:
                target_nt = None
                # Si es un número (entero o decimal)
                if t.replace('.', '', 1).isdigit() and nt_for_numbers:
                    target_nt = nt_for_numbers
                # Si es una palabra/variable
                elif t.isalnum() and nt_for_letters:
                    target_nt = nt_for_letters

                if target_nt:
                    new_prods.append(Production(target_nt, (t,)))
                    known_terminals.add(t)
                    added = True

        if added:
            # Recreamos el parser con la gramática actualizada
            self._grammar = CFG(self._grammar.start(), new_prods)
            self._parser = ChartParser(self._grammar)
        # ---------------------------------

        trees = list(self._parser.parse(tokens))

        if not trees:
            raise ValueError(
                f"La expresión '{expression}' no puede derivarse "
                f"de la gramática definida."
            )

        return trees[0]  # Retornamos el primer árbol encontrado

    # ────────────────────────────────────────────────────────
    # Generar derivación paso a paso
    # ────────────────────────────────────────────────────────
    def get_derivation_steps(self, tree, direction: str = "left"):
        """
        Reconstruye la derivación paso a paso a partir del árbol.

        ALGORITMO:
        1. Se recorren las producciones del árbol en pre-orden:
           - Izquierda: hijos de izquierda a derecha
           - Derecha: hijos de derecha a izquierda
        2. Se aplica cada producción a la forma sentencial actual,
           reemplazando siempre el no-terminal correspondiente
           (el más a la izquierda o el más a la derecha).

        Args:
            tree: Árbol de derivación (nltk.Tree).
            direction: 'left' para derivación izquierda,
                       'right' para derivación derecha.

        Returns:
            Lista de cadenas con cada paso de la derivación.
        """
        # Paso 1: Recolectar producciones en el orden correcto
        productions = self._collect_productions(tree, direction)

        # Paso 2: Obtener los no-terminales de la gramática
        # Se extraen del lado izquierdo de cada producción
        nonterminals = set(
            str(p.lhs()) for p in self._grammar.productions()
        )
        start_symbol = str(self._grammar.start())

        # Paso 3: Reconstruir forma sentencial paso a paso
        steps = [start_symbol]
        current_form = [start_symbol]

        for prod in productions:
            lhs = str(prod.lhs())  # Lado izquierdo de la producción
            rhs = [str(s) for s in prod.rhs()]  # Lado derecho

            # Buscar el no-terminal a expandir según la dirección
            if direction == "left":
                idx = self._find_leftmost_nt(current_form, nonterminals)
            else:
                idx = self._find_rightmost_nt(current_form, nonterminals)

            # Reemplazar el no-terminal por el lado derecho
            if idx is not None and current_form[idx] == lhs:
                current_form = (
                    current_form[:idx] + rhs + current_form[idx + 1:]
                )
                # Formatear para mostrar (sin comillas en terminales)
                display = " ".join(
                    s.strip("'") if s.startswith("'") else s
                    for s in current_form
                )
                steps.append(display)

        return steps

    # ────────────────────────────────────────────────────────
    # Métodos auxiliares (privados)
    # ────────────────────────────────────────────────────────

    def _collect_productions(self, tree, direction: str):
        """
        Recorre el árbol en pre-orden y recolecta las producciones.

        Para derivación IZQUIERDA: recorrido normal (izq -> der)
        Para derivación DERECHA: recorrido invertido (der -> izq)

        Esto garantiza que las producciones se recolectan en el
        mismo orden en que serían aplicadas en la derivación.
        """
        if isinstance(tree, str):
            return []  # Los terminales no tienen producciones

        # La producción usada en este nodo del árbol
        prods = [tree.productions()[0]]

        # Recorrer hijos en el orden correcto
        children = list(tree)
        if direction == "right":
            children = list(reversed(children))

        for child in children:
            prods.extend(self._collect_productions(child, direction))

        return prods

    def _find_leftmost_nt(self, form, nonterminals):
        """Encuentra el índice del no-terminal más a la izquierda."""
        for i, symbol in enumerate(form):
            if symbol in nonterminals:
                return i
        return None

    def _find_rightmost_nt(self, form, nonterminals):
        """Encuentra el índice del no-terminal más a la derecha."""
        for i in range(len(form) - 1, -1, -1):
            if form[i] in nonterminals:
                return i
        return None


# ════════════════════════════════════════════════════════════
# CLASE: ASTNode
# ════════════════════════════════════════════════════════════

class ASTNode:
    """
    Nodo del Árbol de Sintaxis Abstracta (AST).

    Cada nodo tiene una etiqueta (label) y una lista de hijos.
    Los nodos hoja (terminales) no tienen hijos.

    Principios POO aplicados:
    - Composición: un ASTNode contiene otros ASTNode como hijos.
    """

    def __init__(self, label: str, children: list = None):
        self.label = label
        self.children = children or []

    def __repr__(self):
        """Representación textual del nodo (útil para depuración)."""
        if self.children:
            children_str = ", ".join(repr(c) for c in self.children)
            return f"ASTNode({self.label}, [{children_str}])"
        return f"ASTNode({self.label})"


# ════════════════════════════════════════════════════════════
# CLASE: ASTBuilder
# ════════════════════════════════════════════════════════════

class ASTBuilder:
    """
    Construye un AST a partir de un árbol de derivación NLTK.

    Aplica reglas de simplificación para eliminar nodos
    redundantes y conservar solo la estructura esencial.

    Principios POO aplicados:
    - Responsabilidad única: solo se encarga de construir ASTs.
    """

    # Símbolos puramente sintácticos que se eliminan del AST
    SYNTACTIC_SYMBOLS = {"(", ")", "{", "}", "[", "]", ";", ","}

    def build_ast(self, parse_tree) -> ASTNode:
        """
        Convierte un árbol de derivación (nltk.Tree) en un AST.

        Reglas de simplificación aplicadas:
          1. Nodos con un solo hijo → se elimina el nodo intermedio
             y se "sube" el hijo directamente (cadenas unitarias).
          2. Símbolos sintácticos (paréntesis, etc.) → se eliminan.
          3. Nodos que quedan sin hijos → se eliminan también.

        Args:
            parse_tree: Árbol de derivación de NLTK (nltk.Tree).

        Returns:
            ASTNode: Raíz del árbol de sintaxis abstracta.
        """
        return self._simplify(parse_tree)

    def _simplify(self, tree) -> ASTNode:
        """
        Simplifica recursivamente un nodo del árbol.

        Se recorre el árbol de abajo hacia arriba (post-orden),
        simplificando cada subárbol antes de decidir qué hacer
        con el nodo actual.
        """
        # CASO BASE: nodo terminal (hoja del árbol)
        if isinstance(tree, str):
            clean = tree.strip("'\"")
            if clean in self.SYNTACTIC_SYMBOLS:
                return None  # Eliminar símbolos sintácticos
            return ASTNode(clean)

        children = []
        terminals_in_this_prod = []

        # Recorrer los hijos reales del árbol de derivación
        for child in tree:
            # Detectar si este hijo es un terminal explícito introducido en esta regla
            if isinstance(child, str):
                clean = child.strip("'\"")
                if clean not in self.SYNTACTIC_SYMBOLS:
                    terminals_in_this_prod.append(clean)

            simplified = self._simplify(child)
            if simplified is not None:
                children.append(simplified)

        # REGLA 1: Si solo tiene un hijo, eliminamos este nodo
        # intermedio (no-terminal) y subimos el hijo directamente.
        if len(children) == 1:
            return children[0]

        # REGLA 2: Si no quedan hijos, este nodo es innecesario
        if len(children) == 0:
            return None

        # REGLA 3: Si esta producción introdujo un terminal directamente (ej. '+', '*'),
        # usamos ese terminal como el nodo raíz de este subárbol, eliminando el no-terminal (E, T, etc.)
        if terminals_in_this_prod:
            root_label = terminals_in_this_prod[0]
            operands = []
            found_root = False
            
            for c in children:
                # Omitimos el nodo terminal que ahora será la raíz para no duplicarlo como hijo
                if not found_root and c.label == root_label and not c.children:
                    found_root = True
                else:
                    operands.append(c)
                    
            return ASTNode(root_label, operands)

        # Nodo con múltiples hijos sin terminal explícito: se conserva el no-terminal por defecto
        # (para gramáticas que no sean estrictamente expresiones aritméticas)
        return ASTNode(tree.label(), children)
