"""Tests for dashboard task distribution rendering."""

from ui.dashboard import _build_task_distribution_html


def test_task_distribution_shows_status_shares_and_separate_overdue_count():
    html = _build_task_distribution_html(
        {
            "pending_tasks": 2,
            "in_progress_tasks": 1,
            "completed_tasks": 1,
            "overdue_tasks": 1,
        }
    )

    assert html.startswith("<div class=\"distribution-card\">")
    assert "4</strong><span> tasks tracked" in html
    assert "Pending</span><span class=\"distribution-row-value\"><strong>2</strong><span>50%" in html
    assert "In progress</span><span class=\"distribution-row-value\"><strong>1</strong><span>25%" in html
    assert "Completed</span><span class=\"distribution-row-value\"><strong>1</strong><span>25%" in html
    assert html.count('class="distribution-row"') == 3
    assert "1 overdue task needs attention" in html
    assert "Overdue backlog" not in html


def test_task_distribution_has_clear_empty_state():
    html = _build_task_distribution_html(
        {
            "pending_tasks": 0,
            "in_progress_tasks": 0,
            "completed_tasks": 0,
            "overdue_tasks": 0,
        }
    )

    assert "No tasks yet." in html
