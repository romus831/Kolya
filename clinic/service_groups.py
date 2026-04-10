"""Группировка услуг по направлениям (веткам) для страницы списка и навигации."""

from __future__ import annotations

from typing import Any


def build_service_groups(
    rows: list[Any],
    branches,
    *,
    filter_branch=None,
) -> list[dict[str, Any]]:
    """
    Собирает service_groups в том же формате, что ожидает service_list.html.

    :param rows: список Service (уже отфильтрованный и отсортированный)
    :param branches: итерабельный набор активных ServiceBranch в нужном порядке
    :param filter_branch: если задан — одна группа для выбранной ветки (страница с ?branch=)
    """
    if filter_branch is not None:
        if filter_branch and rows:
            return [{'branch': filter_branch, 'services': rows}]
        return []

    groups: list[dict[str, Any]] = []
    for b in branches:
        slist = [s for s in rows if s.branch_id == b.pk]
        if slist:
            groups.append({'branch': b, 'services': slist})
    unassigned = [s for s in rows if s.branch_id is None]
    if unassigned:
        groups.append(
            {
                'branch': None,
                'section_title': 'Общие услуги',
                'services': unassigned,
            },
        )
    return groups
