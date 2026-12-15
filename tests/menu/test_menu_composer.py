from prototools.components.layout import Layout
from prototools.components.style import Style
from prototools.menu.composer import Composer


def test_composer_components_have_independent_layouts():
    builder = Composer()
    header = builder._header(title="Menu")
    footer = builder._footer()
    assert header.layout is not footer.layout
    assert header.style is not footer.style
    header.layout.padding.left = 10
    assert footer.layout.padding.left != 10


def test_component_layout_overrides_builder_default():
    layout = Layout()
    layout.padding.left = 5
    builder = Composer(layout=layout)
    header = builder._header(title="Menu")
    assert header.layout.padding.left == 5
    assert header.layout is not layout


def test_component_layout_override_is_independent():
    layout = Layout()
    layout.padding.left = 5
    builder = Composer()
    header = builder._header(title="Menu", layout=layout)
    layout.padding.left = 20
    assert header.layout.padding.left == 5


def test_composer():
    layout = Layout()
    style = Style()
    builder = Composer(layout=layout, style=style)
    header = builder._header(title="Hello")
    text = builder._text(text="World")
    footer = builder._footer()
    assert header.layout is not layout
    assert text.layout is not layout
    assert footer.layout is not layout
    assert header.style is not style
    assert text.style is not style
    assert footer.style is not style
    header.padding.left = 10
    assert text.padding.left != 10
    assert footer.padding.left != 10
