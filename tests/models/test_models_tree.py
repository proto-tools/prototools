from prototools.models.tree import Node, build_tree, preorder, search


def test_node():
    node = Node(10)
    assert node.value == 10
    assert node.left is None
    assert node.right is None


def test_node_with_children():
    left = Node(5)
    right = Node(15)
    node = Node(10, left=left, right=right)
    assert node.left is left
    assert node.right is right


def test_node_str():
    node = Node(10)
    assert str(node) == "10"


def test_search_finds_root():
    root = Node(10)
    assert search(root, 10) is root


def test_search_finds_left_child():
    left = Node(5)
    root = Node(10, left=left)
    assert search(root, 5) is left


def test_search_finds_right_child():
    right = Node(15)
    root = Node(10, right=right)
    assert search(root, 15) is right


def test_search_returns_none_when_value_is_missing():
    root = Node(10, left=Node(5), right=Node(15))
    assert search(root, 20) is None


def test_search_empty_tree():
    assert search(None, 10) is None


def test_preorder_empty_tree():
    assert preorder(None) == []


def test_preorder():
    root = Node(
        4,
        left=Node(2, left=Node(1), right=Node(3)),
        right=Node(6, left=Node(5), right=Node(7)),
    )
    assert preorder(root) == [4, 2, 1, 3, 6, 5, 7]


def test_preorder_accepts_existing_output():
    root = Node(2, left=Node(1), right=Node(3))
    output = ["start"]
    result = preorder(root, output)
    assert result == ["start", 2, 1, 3]
    assert output == ["start", 2, 1, 3]


def test_build_tree_empty():
    assert build_tree(None) == ([], 0, 0, 0)


def test_build_tree_single_node():
    result = build_tree(Node(10))
    assert result[0] == ["10", "  "]
    assert result[1] == 2


def test_build_tree_with_left_child():
    root = Node(10, left=Node(5))
    lines, width, root_start, root_end = build_tree(root)
    assert lines
    assert width == len(lines[0])
    assert root_start <= root_end


def test_build_tree_with_right_child():
    root = Node(10, right=Node(15))
    lines, width, root_start, root_end = build_tree(root)
    assert lines
    assert width == len(lines[0])
    assert root_start <= root_end


def test_build_tree_with_both_children():
    root = Node(10, left=Node(5), right=Node(15))
    lines, width, root_start, root_end = build_tree(root)
    assert len(lines) == 4
    assert width == len(lines[0])
    assert root_start <= root_end


def test_build_tree_include_index():
    root = Node(10, left=Node(5), right=Node(15))
    lines, _, _, _ = build_tree(root, include_index=True)
    assert "0-10" in lines[0]
    assert "1-5" in "\n".join(lines)
    assert "2-15" in "\n".join(lines)


def test_build_tree_custom_delimiter():
    root = Node(10)
    lines, _, _, _ = build_tree(root, include_index=True, delimiter=":")
    assert lines[0] == "0:10"


def test_node_str_renders_tree():
    root = Node(4, left=Node(2), right=Node(6))
    result = str(root)
    assert "4" in result
    assert "2" in result
    assert "6" in result
    assert "/" in result
    assert "\\" in result
