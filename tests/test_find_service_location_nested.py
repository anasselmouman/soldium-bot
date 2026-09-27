# -*- coding: utf-8 -*-
"""Regression: find_service_location must resolve Catalog trees at any depth."""

from __future__ import annotations

import utils.services as services_mod
from utils.services import find_service_location


def _svc(sid: str, name: str = "خدمة") -> dict:
    return {
        "id": sid,
        "name": name,
        "price": 1.5,
        "min": 100,
        "max": 10000,
        "price_per_unit": False,
    }


def _node(entry_id: str, title: str, *, items=None, sections=None, subsections=None):
    return {
        "title": title,
        "entry_id": entry_id,
        "items": list(items or []),
        "direct_items": [],
        "sections": dict(sections or {}),
        "subsections": dict(subsections or {}),
    }


def test_find_service_platform_section_items(monkeypatch):
    """platform → section → items"""
    tree = {
        "ent_telegram_root": _node(
            "ent_telegram_root",
            "✈️ تيليجرام",
            sections={
                "ent_views": _node(
                    "ent_views",
                    "مشاهدات",
                    items=[_svc("svc_views_shallow", "مشاهدة")],
                )
            },
        )
    }
    monkeypatch.setattr(services_mod, "_services", lambda: tree)
    located = find_service_location("svc_views_shallow")
    assert located is not None
    service, platform, section, subsection = located
    assert service["id"] == "svc_views_shallow"
    assert platform == "ent_telegram_root"
    assert section == "ent_views"
    assert subsection is None


def test_find_service_platform_section_subsection_items(monkeypatch):
    """platform → section → subsection (Legacy key) → items"""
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
                            items=[_svc("svc_ig_premium", "إعجاب بريميوم")],
                        )
                    },
                )
            },
        )
    }
    monkeypatch.setattr(services_mod, "_services", lambda: tree)
    located = find_service_location("svc_ig_premium")
    assert located is not None
    service, platform, section, subsection = located
    assert service["id"] == "svc_ig_premium"
    assert platform == "instagram"
    assert section == "likes"
    assert subsection == "premium"


def test_find_service_platform_section_section_items(monkeypatch):
    """platform → section → nested section (Catalog) → items — the Telegram bug."""
    tree = {
        "ent_tg": _node(
            "ent_tg",
            "تيليجرام",
            sections={
                "ent_interactions": _node(
                    "ent_interactions",
                    "تفاعلات المنشورات",
                    sections={
                        "ent_normal_interactions": _node(
                            "ent_normal_interactions",
                            "تفاعلات عادية",
                            items=[_svc("svc_tg_interaction", "تفاعل")],
                        )
                    },
                )
            },
        )
    }
    monkeypatch.setattr(services_mod, "_services", lambda: tree)
    located = find_service_location("svc_tg_interaction")
    assert located is not None
    service, platform, section, subsection = located
    assert service["id"] == "svc_tg_interaction"
    assert platform == "ent_tg"
    assert section == "ent_interactions"
    assert subsection == "ent_normal_interactions"


def test_find_service_deeper_nested_sections(monkeypatch):
    """platform → section → section → section → items"""
    tree = {
        "ent_tg": _node(
            "ent_tg",
            "تيليجرام",
            sections={
                "ent_views": _node(
                    "ent_views",
                    "مشاهدات",
                    sections={
                        "ent_past": _node(
                            "ent_past",
                            "سابقة",
                            sections={
                                "ent_past_auto": _node(
                                    "ent_past_auto",
                                    "تلقائي",
                                    items=[_svc("svc_tg_views_deep", "مشاهدة عميقة")],
                                )
                            },
                        )
                    },
                )
            },
        )
    }
    monkeypatch.setattr(services_mod, "_services", lambda: tree)
    located = find_service_location("svc_tg_views_deep")
    assert located is not None
    service, platform, section, subsection = located
    assert service["id"] == "svc_tg_views_deep"
    assert platform == "ent_tg"
    assert section == "ent_views"
    # Deepest node kept as subsection context
    assert subsection == "ent_past_auto"


def test_find_service_non_telegram_shallow_still_works(monkeypatch):
    """Non-Telegram shallow tree (Facebook-like) still resolves."""
    tree = {
        "facebook": _node(
            "facebook",
            "فيسبوك",
            sections={
                "followers_members": _node(
                    "followers_members",
                    "متابعون",
                    items=[_svc("svc_fb_followers", "متابعين فيسبوك")],
                )
            },
        )
    }
    monkeypatch.setattr(services_mod, "_services", lambda: tree)
    located = find_service_location("svc_fb_followers")
    assert located is not None
    service, platform, section, subsection = located
    assert service["id"] == "svc_fb_followers"
    assert platform == "facebook"
    assert section == "followers_members"
    assert subsection is None


def test_find_service_missing_returns_none(monkeypatch):
    tree = {
        "ent_tg": _node(
            "ent_tg",
            "تيليجرام",
            sections={
                "ent_views": _node(
                    "ent_views",
                    "مشاهدات",
                    items=[_svc("svc_exists")],
                )
            },
        )
    }
    monkeypatch.setattr(services_mod, "_services", lambda: tree)
    assert find_service_location("svc_does_not_exist") is None
    assert find_service_location("") is None
    assert find_service_location("   ") is None


def test_order_service_callback_id_resolves_nested_catalog(monkeypatch):
    """Simulate Telegram callback ``order:service:svc_*`` extraction + lookup."""
    sid = "svc_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    tree = {
        "ent_tg": _node(
            "ent_tg",
            "تيليجرام",
            sections={
                "ent_interactions": _node(
                    "ent_interactions",
                    "تفاعلات",
                    sections={
                        "ent_premium": _node(
                            "ent_premium",
                            "بريميوم",
                            items=[
                                {
                                    **_svc(sid, "تفاعل بريميوم"),
                                    "price": 2.0,
                                    "min": 50,
                                    "max": 5000,
                                    "provider_slug": "gozibra",
                                    "provider_account": "telegram",
                                    "external_service_id": "9999",
                                }
                            ],
                        )
                    },
                )
            },
        )
    }
    monkeypatch.setattr(services_mod, "_services", lambda: tree)

    callback_data = f"order:service:{sid}"
    assert len(callback_data.encode("utf-8")) <= 64
    extracted = callback_data.split(":", maxsplit=2)[2]
    assert extracted == sid

    located = find_service_location(extracted)
    assert located is not None
    service, platform, section, subsection = located
    assert service["id"] == sid
    assert platform == "ent_tg"
    assert section == "ent_interactions"
    assert subsection == "ent_premium"
    assert service["price"] == 2.0
    assert service["min"] == 50
    assert service["max"] == 5000
    assert service["provider_slug"] == "gozibra"
