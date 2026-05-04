# ============================================================
# tree_visualizer.py - Visualizador de Árboles con Matplotlib
# ============================================================

import matplotlib
matplotlib.use("Qt5Agg")

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from matplotlib.path import Path
import matplotlib.patches as patches

# COLORES Y ESTILOS
_COLOR_NT        = "#533483"   # Púrpura (no-terminales)
_COLOR_NT_BORDE  = "#7B52AB"   # Púrpura claro
_COLOR_T         = "#E94560"   # Rojo coral (terminales)
_COLOR_T_BORDE   = "#FF6B6B"   # Rojo suave
_COLOR_TEXTO     = "#FFFFFF"   # Blanco
_COLOR_LINEA     = "#533483"   # Púrpura suave
_COLOR_FONDO     = "#1A1A2E"   # Azul noche

class TreeCanvas(FigureCanvasQTAgg):
    """
    Canvas de matplotlib embebido en PyQt5 para dibujar árboles.
    """

    def __init__(self, parent=None):
        self.fig = Figure(figsize=(8, 5), dpi=100)
        self.fig.patch.set_facecolor(_COLOR_FONDO)
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.setParent(parent)
        self._clear()

    def _clear(self):
        self.ax.clear()
        self.ax.axis("off")
        self.ax.set_facecolor(_COLOR_FONDO)

    def draw_nltk_tree(self, tree, title: str = ""):
        self._clear()
        if title:
            self.ax.set_title(title, fontsize=13, fontweight="bold", pad=15, color=_COLOR_TEXTO)

        positions = {}
        labels = {}
        edges = []

        leaf_x = [0]
        node_id_gen = [0]
        self._layout_nltk(tree, positions, labels, edges, leaf_x, node_id_gen, depth=0)

        self._render(positions, labels, edges, is_ast=False)
        self.fig.tight_layout()
        self.draw()

    def draw_ast(self, ast_node, title: str = ""):
        self._clear()
        if title:
            self.ax.set_title(title, fontsize=13, fontweight="bold", pad=15, color=_COLOR_TEXTO)

        positions = {}
        labels = {}
        edges = []

        leaf_x = [0]
        node_id_gen = [0]
        self._layout_ast(ast_node, positions, labels, edges, leaf_x, node_id_gen, depth=0)

        self._render(positions, labels, edges, is_ast=True)
        self.fig.tight_layout()
        self.draw()

    def _layout_nltk(self, tree, positions, labels, edges, leaf_x, node_id_gen, depth, parent_id=None):
        node_id = node_id_gen[0]
        node_id_gen[0] += 1

        if isinstance(tree, str):
            positions[node_id] = (leaf_x[0], -depth)
            labels[node_id] = tree
            leaf_x[0] += 1
            if parent_id is not None:
                edges.append((parent_id, node_id))
            return node_id

        labels[node_id] = tree.label()
        if parent_id is not None:
            edges.append((parent_id, node_id))

        child_ids = []
        for child in tree:
            cid = self._layout_nltk(child, positions, labels, edges, leaf_x, node_id_gen, depth + 1, node_id)
            child_ids.append(cid)

        child_xs = [positions[cid][0] for cid in child_ids]
        x = sum(child_xs) / len(child_xs)
        positions[node_id] = (x, -depth)

        return node_id

    def _layout_ast(self, node, positions, labels, edges, leaf_x, node_id_gen, depth, parent_id=None):
        node_id = node_id_gen[0]
        node_id_gen[0] += 1

        labels[node_id] = node.label
        if parent_id is not None:
            edges.append((parent_id, node_id))

        if not node.children:
            positions[node_id] = (leaf_x[0], -depth)
            leaf_x[0] += 1
            return node_id

        child_ids = []
        for child in node.children:
            cid = self._layout_ast(child, positions, labels, edges, leaf_x, node_id_gen, depth + 1, node_id)
            child_ids.append(cid)

        child_xs = [positions[cid][0] for cid in child_ids]
        x = sum(child_xs) / len(child_xs)
        positions[node_id] = (x, -depth)

        return node_id

    def _render(self, positions, labels, edges, is_ast=False):
        parents = set(p for p, _ in edges)

        # 1. Dibujar aristas (líneas curvas de bezier)
        for parent_id, child_id in edges:
            px, py = positions[parent_id]
            cx, cy = positions[child_id]
            
            # Curva Bezier
            dy = abs(py - cy)
            path_data = [
                (Path.MOVETO, (px, py)),
                (Path.CURVE4, (px, py - dy/2)),
                (Path.CURVE4, (cx, cy + dy/2)),
                (Path.CURVE4, (cx, cy)),
            ]
            codes, verts = zip(*path_data)
            path = Path(verts, codes)
            patch = patches.PathPatch(path, facecolor='none', edgecolor=_COLOR_LINEA, lw=2.0, zorder=1)
            self.ax.add_patch(patch)

        # 2. Dibujar nodos (rectángulos redondeados)
        for nid, (x, y) in positions.items():
            label = labels[nid]
            is_leaf = nid not in parents

            if is_leaf:
                bbox = dict(
                    boxstyle="round,pad=0.5,rounding_size=0.3",
                    facecolor=_COLOR_T,
                    edgecolor=_COLOR_T_BORDE,
                    linewidth=2.0
                )
                fontweight = "bold"
            else:
                bbox = dict(
                    boxstyle="round,pad=0.5,rounding_size=0.3",
                    facecolor=_COLOR_NT,
                    edgecolor=_COLOR_NT_BORDE,
                    linewidth=2.0
                )
                fontweight = "bold"

            self.ax.text(
                x, y, label,
                ha="center", va="center",
                fontsize=11, fontweight=fontweight,
                color=_COLOR_TEXTO,
                bbox=bbox, zorder=2
            )

        # 3. Ajustar límites
        if positions:
            all_x = [p[0] for p in positions.values()]
            all_y = [p[1] for p in positions.values()]
            margin_x = max(1, (max(all_x) - min(all_x)) * 0.15)
            margin_y = max(1, (max(all_y) - min(all_y)) * 0.2)
            self.ax.set_xlim(min(all_x) - margin_x, max(all_x) + margin_x)
            self.ax.set_ylim(min(all_y) - margin_y, max(all_y) + margin_y)

