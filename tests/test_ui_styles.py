"""Tests for selectable Streamlit color themes."""

import pytest

from ui.styles import THEMES, apply_custom_styles


def _relative_luminance(color):
    channels = [int(color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast_ratio(foreground, background):
    lighter, darker = sorted(
        (_relative_luminance(foreground), _relative_luminance(background)),
        reverse=True,
    )
    return (lighter + 0.05) / (darker + 0.05)


@pytest.mark.parametrize("theme", list(THEMES))
def test_apply_custom_styles_emits_selected_palette(theme, monkeypatch):
    rendered = []
    monkeypatch.setattr("ui.styles.st.markdown", lambda content, **kwargs: rendered.append(content))

    apply_custom_styles(theme)

    assert len(rendered) == 1
    assert THEMES[theme]["accent"] in rendered[0]
    assert THEMES[theme]["highlight"] in rendered[0]
    assert THEMES[theme]["text"] in rendered[0]
    assert THEMES[theme]["status_overdue"] in rendered[0]
    assert "stMarkdownContainer" in rendered[0]
    assert "input::placeholder" in rendered[0]
    assert '[role="combobox"]' in rendered[0]
    assert "stAlertContainer" in rendered[0]
    assert "planner-day-header" in rendered[0]


@pytest.mark.parametrize("theme,palette", THEMES.items())
def test_theme_text_colors_meet_wcag_aa_contrast(theme, palette):
    foregrounds = [
        palette["text"],
        palette["muted"],
        palette["status_pending_text"],
        palette["status_progress_text"],
        palette["status_complete_text"],
        palette["status_overdue_text"],
    ]
    surfaces = [palette["background"], palette["surface"], palette["surface_alt"]]

    for foreground in foregrounds:
        for surface in surfaces:
            assert _contrast_ratio(foreground, surface) >= 4.5, (
                f"{theme}: {foreground} on {surface} does not meet WCAG AA"
            )


def test_dark_themes_set_dark_control_color_scheme(monkeypatch):
    rendered = []
    monkeypatch.setattr("ui.styles.st.markdown", lambda content, **kwargs: rendered.append(content))

    for theme in ("Dark", "Black & White"):
        apply_custom_styles(theme)
        assert 'color-scheme: dark' in rendered[-1]


def test_apply_custom_styles_rejects_unknown_theme(monkeypatch):
    monkeypatch.setattr("ui.styles.st.markdown", lambda *args, **kwargs: None)

    with pytest.raises(ValueError, match="Unknown theme"):
        apply_custom_styles("unknown")
