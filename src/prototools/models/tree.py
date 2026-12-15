from __future__ import annotations

from collections.abc import MutableSequence
from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class Node:
    """Node of a binary search tree.

    Args:
        value (Any): Value stored in the node.
        left (Node | None): Left child. Defaults to ``None``.
        right (Node | None): Right child. Defaults to ``None``.
    """

    value: Any
    left: Node | None = None
    right: Node | None = None

    def __str__(self) -> str:
        lines, _, _, _ = build_tree(self)
        return "\n".join(line.rstrip() for line in lines if line.strip())


def search(root: Node | None, value: Any) -> Node | None:
    """Search for a value in a binary search tree.

    Args:
        root (Node | None): Root node of the tree.
        value (Any): Value to search for.

    Returns:
        Node | None: The node containing ``value``, or ``None`` when the
            value is not present.
    """
    if root is None or root.value == value:
        return root
    if root.value < value:
        return search(root.right, value)
    return search(root.left, value)


def preorder(
    root: Node | None, output: MutableSequence[Any] | None = None
) -> list[Any]:
    """Return the tree values using preorder traversal.

    Args:
        root (Node | None): Root node of the tree.
        output (MutableSequence[Any] | None): Optional collection to
            populate. Defaults to ``None``.

    Returns:
        list[Any]: Values in preorder traversal.
    """
    result = [] if output is None else output
    if root is None:
        return list(result)
    result.append(root.value)
    preorder(root.left, result)
    preorder(root.right, result)
    return list(result)


def _format_node(value: Any, index: int, include_index: bool, delimiter: str) -> str:
    """Format a node value for tree rendering."""
    if include_index:
        return f"{index}{delimiter}{value}"
    return str(value)


def _get_line(lines: list[str], index: int, width: int) -> str:
    """Return a tree line or a blank line with the given width."""
    if index < len(lines):
        return lines[index]
    return " " * width


def _build_branches(
    node_text: str,
    l_width: int,
    l_start: int,
    l_end: int,
    r_width: int,
    r_start: int,
    r_end: int,
) -> tuple[str, str, int, int, int]:
    """Build the node and connector lines for a tree node.

    Returns:
        tuple[str, str, int, int, int]:
            Top line, connector line, root start, root end and gap width.
    """
    node_width = len(node_text)
    top_l: list[str] = []
    connector_l: list[str] = []
    if l_width:
        l_center = (l_start + l_end) // 2 + 1
        top_l.extend((" " * (l_center + 1), "_" * (l_width - l_center)))
        connector_l.extend((" " * l_center + "/", " " * (l_width - l_center)))
        root_start = l_width + 1
        gap_w = node_width + 1
    else:
        root_start = 0
        gap_w = node_width
    top_l.append(node_text)
    connector_l.append(" " * node_width)
    if r_width:
        r_center = (r_start + r_end) // 2
        top_l.extend(("_" * r_center, " " * (r_width - r_center + 1)))
        connector_l.extend((" " * r_center + "\\", " " * (r_width - r_center)))
        gap_w += 1
    root_end = root_start + node_width - 1
    return ("".join(top_l), "".join(connector_l), root_start, root_end, gap_w)


def _merge_tree(
    top_l: str,
    connector_l: str,
    l_lines: list[str],
    l_width: int,
    r_lines: list[str],
    r_width: int,
    gap_w: int,
) -> list[str]:
    """Merge child trees below the current node."""
    gap = " " * gap_w
    lines = [top_l, connector_l]
    for index in range(max(len(l_lines), len(r_lines))):
        left_line = _get_line(l_lines, index, l_width)
        right_line = _get_line(r_lines, index, r_width)
        lines.append(left_line + gap + right_line)
    return lines


def build_tree(
    root: Node | None,
    curr_index: int = 0,
    include_index: bool = False,
    delimiter: str = "-",
) -> tuple[list[str], int, int, int]:
    """Build a visual representation of a binary tree.

    Args:
        root (Node | None): Root node of the tree.
        curr_index (int): Index assigned to the current node.
            Defaults to ``0``.
        include_index (bool): Whether to include the node index.
            Defaults to ``False``.
        delimiter (str): Separator between index and value.
            Defaults to ``"-"``.

    Returns:
        tuple[list[str], int, int, int]:
            Rendered lines, total width, root start position and root end
            position.
    """
    if root is None:
        return [], 0, 0, 0
    node_text = _format_node(root.value, curr_index, include_index, delimiter)
    l_lines, l_width, l_start, l_end = build_tree(
        root.left, 2 * curr_index + 1, include_index, delimiter
    )
    r_lines, r_width, r_start, r_end = build_tree(
        root.right, 2 * curr_index + 2, include_index, delimiter
    )
    (top_l, connector_l, root_start, root_end, gap_w) = _build_branches(
        node_text, l_width, l_start, l_end, r_width, r_start, r_end
    )
    lines = _merge_tree(top_l, connector_l, l_lines, l_width, r_lines, r_width, gap_w)
    return lines, len(top_l), root_start, root_end
