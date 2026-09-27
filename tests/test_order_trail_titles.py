# -*- coding: utf-8 -*-
"""Breadcrumb trail must show human titles, never raw Catalog ent_* ids."""

from __future__ import annotations

import handlers.orders as orders_mod
import utils.services as services_mod
from utils.services import find_nav_node_title, is_internal_nav_key


def _node(entry_id: str, title: str, *, items=None, sections=None, subsections=None):
    return {
        "title": title,
        "entry_id": entry_id,
        "items": list(items or []),
        "direct_items": [],
        "sections": dict(sections or {}),
        "subsections": dict(subsections or {}),
    }


def test_find_nav_node_title_nested_sections():
    tree = _node(
        "ent_tg",
        "تيليجرام",
        sections={
            "ent_interactions": _node(
                "ent_interactions",
                "تفاعلات المنشورات",
                sections={
                    "ent_normal": _node(
                        "ent_normal",
                        "تفاعلات عادية",
                        items=[{"id": "svc_1", "name": "قلب"}],
                    )
                },
            )
        },
    )
    assert find_nav_node_title(tree, "ent_interactions") == "تفاعلات المنشورات"
    assert find_nav_node_title(tree, "ent_normal") == "تفاعلات عادية"
    assert find_nav_node_title(tree, "ent_missing") is None


def test_is_internal_nav_key():
    assert is_internal_nav_key("ent_f9a5546526b14c478fcfc372f68657f9")
    assert is_internal_nav_key("svc_abc")
    assert not is_internal_nav_key("likes")
    assert not is_internal_nav_key("instagram")


def test_trail_resolves_nested_catalog_section_title(monkeypatch):
    """Bug: nested Catalog node stored as subsection_key leaked raw ent_* in UI."""
    tree = {
        "ent_tg": _node(
            "ent_tg",
            "✈️ تيليجرام ✈️",
            sections={
                "ent_interactions": _node(
                    "ent_interactions",
                    "⚡ تفاعلات المنشورات ⚡",
                    sections={
                        "ent_f9a5546526b14c478fcfc372f68657f9": _node(
                            "ent_f9a5546526b14c478fcfc372f68657f9",
                            "⚡ تفاعلات حسابات عادية ⚡",
                            items=[
                                {
                                    "id": "svc_heart",
                                    "name": "❤️ تفاعل قلب حب ❤️",
                                    "price": 0.779,
                                    "min": 10,
                                    "max": 200000,
                                }
                            ],
                        )
                    },
                )
            },
        )
    }
    monkeypatch.setattr(orders_mod, "_services", lambda: tree)
    monkeypatch.setattr(services_mod, "_services", lambda: tree)

    trail = orders_mod._trail_from_order_context(
        "ent_tg",
        "ent_interactions",
        "ent_f9a5546526b14c478fcfc372f68657f9",
        service_name="❤️ تفاعل قلب حب ❤️",
        step_label="تفاصيل الخدمة",
    )
    joined = " > ".join(trail)
    assert "ent_f9a5546526b14c478fcfc372f68657f9" not in joined
    assert "ent_tg" not in joined
    assert "ent_interactions" not in joined
    assert "تيليجرام" in trail[0]
    assert "تفاعلات المنشورات" in trail[1]
    assert "تفاعلات حسابات عادية" in trail[2]
    assert trail[3] == "❤️ تفاعل قلب حب ❤️"
    assert trail[4] == "تفاصيل الخدمة"


def test_trail_skips_unresolved_ent_id(monkeypatch):
    tree = {
        "ent_tg": _node(
            "ent_tg",
            "تيليجرام",
            sections={
                "ent_views": _node("ent_views", "مشاهدات", items=[]),
            },
        )
    }
    monkeypatch.setattr(orders_mod, "_services", lambda: tree)
    trail = orders_mod._trail_from_order_context(
        "ent_tg",
        "ent_views",
        "ent_does_not_exist_zzzz",
        service_name="خدمة",
        step_label="تفاصيل الخدمة",
    )
    assert all(not str(p).startswith("ent_") for p in trail)
    assert "مشاهدات" in trail
    assert "خدمة" in trail


def test_trail_legacy_subsection_still_works(monkeypatch):
    tree = {
        "instagram": _node(
            "instagram",
            "إنستغرام",
            sections={
                "likes": _node(
                    "likes",
                    "إعجابات",
                    subsections={
                        "premium": _node(
                            "premium",
                            "بريميوم",
                            items=[{"id": "svc_ig", "name": "لايك"}],
                        )
                    },
                )
            },
        )
    }
    monkeypatch.setattr(orders_mod, "_services", lambda: tree)
    trail = orders_mod._trail_from_order_context(
        "instagram",
        "likes",
        "premium",
        service_name="لايك",
    )
    assert trail == ("إنستغرام", "إعجابات", "بريميوم", "لايك")
