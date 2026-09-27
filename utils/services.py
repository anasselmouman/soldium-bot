from __future__ import annotations

from collections.abc import Iterator

from storefront import navigation_tree
from utils.money import to_decimal

ServiceLocation = tuple[dict, str, str | None, str | None]


def _services() -> dict:
    return navigation_tree()


def get_category_title(category_key: str) -> str:
    category = _services().get(category_key)
    if not category:
        return "غير معروف"
    return str(category["title"])


def _child_nav_buckets(bucket: dict) -> list[tuple[str, dict]]:
    """Navigable child nodes: Catalog nested ``sections`` + Legacy ``subsections``."""
    out: list[tuple[str, dict]] = []
    seen: set[str] = set()
    for key, child in (bucket.get("sections") or {}).items():
        sk = str(key)
        if sk in seen or not isinstance(child, dict):
            continue
        seen.add(sk)
        out.append((sk, child))
    for key, child in (bucket.get("subsections") or {}).items():
        sk = str(key)
        if sk in seen or not isinstance(child, dict):
            continue
        seen.add(sk)
        out.append((sk, child))
    return out


def _iter_items_in_bucket(bucket: dict) -> Iterator[dict]:
    """Yield service dicts hosted directly on a node (items + direct_items)."""
    for item in list(bucket.get("items") or []):
        if isinstance(item, dict):
            yield item
    for item in list(bucket.get("direct_items") or []):
        if isinstance(item, dict):
            yield item


def _walk_catalog_node(
    bucket: dict,
    platform_key: str,
    section_key: str | None,
    subsection_key: str | None,
) -> Iterator[ServiceLocation]:
    """Recursively yield services under a Catalog/Legacy navigation bucket.

    Location convention (compatible with shallow Legacy trees):
    - platform root item → (section=None, subsection=None)
      except root ``direct_items`` which keep section=\"direct\"
    - under first-level node → (section=<node>, subsection=None)
    - under second-or-deeper node → (section=<first-level>, subsection=<deepest node>)
    """
    for item in _iter_items_in_bucket(bucket):
        yield item, platform_key, section_key, subsection_key

    for child_key, child in _child_nav_buckets(bucket):
        if section_key is None:
            next_section: str | None = child_key
            next_subsection: str | None = None
        else:
            # Keep the first-level section; deepest node becomes subsection.
            next_section = section_key
            next_subsection = child_key
        yield from _walk_catalog_node(
            child, platform_key, next_section, next_subsection
        )


def _iter_catalog_entries() -> Iterator[ServiceLocation]:
    """Walk the full storefront navigation tree to arbitrary depth.

    Supports Catalog recursive ``sections`` and Legacy ``subsections``.
    """
    for platform_key, category in _services().items():
        if not isinstance(category, dict):
            continue
        # Preserve Legacy/Catalog root ``items`` (section=None).
        for item in list(category.get("items") or []):
            if isinstance(item, dict):
                yield item, str(platform_key), None, None
        # Preserve root ``direct_items`` marker used by Legacy loaders.
        for item in list(category.get("direct_items") or []):
            if isinstance(item, dict):
                yield item, str(platform_key), "direct", None
        for child_key, child in _child_nav_buckets(category):
            yield from _walk_catalog_node(
                child, str(platform_key), child_key, None
            )


def find_nav_node_title(root: dict, node_key: str) -> str | None:
    """Resolve a human title for a nav key under ``root`` (any depth).

    Searches Catalog ``sections`` and Legacy ``subsections``. Returns None when
    the key is missing or has no usable title (caller must not leak raw IDs).
    """
    target = str(node_key or "").strip()
    if not target or not isinstance(root, dict):
        return None

    def walk(bucket: dict) -> str | None:
        for key, child in _child_nav_buckets(bucket):
            if key == target:
                title = child.get("title")
                if title is None:
                    return None
                text = str(title).strip()
                return text or None
            found = walk(child)
            if found is not None:
                return found
        return None

    return walk(root)


def is_internal_nav_key(key: str | None) -> bool:
    """True for Catalog/storefront internal ids that must not appear in UI."""
    k = str(key or "").strip().lower()
    return k.startswith("ent_") or k.startswith("svc_")


def find_service_by_id(service_id: str) -> dict | None:
    located = find_service_location(service_id)
    return located[0] if located else None


def find_service_location(service_id: str) -> ServiceLocation | None:
    sid = str(service_id).strip()
    if not sid:
        return None
    for item, platform_key, section_key, subsection_key in _iter_catalog_entries():
        if str(item.get("id", "")) == sid:
            return item, platform_key, section_key, subsection_key
    return None


def compute_effective_limits(
    local_min: int,
    local_max: int,
    provider_limits: tuple[int, int] | None,
    *,
    quantity_cap: int | None = None,
) -> tuple[int, int]:
    """تقاطع حدود الكتالوج مع حدود المزود وحد الأمان العام."""
    capped_max = local_max
    if quantity_cap is not None and quantity_cap > 0:
        capped_max = min(capped_max, quantity_cap)
    if provider_limits is None:
        return local_min, max(local_min, capped_max)
    provider_min, provider_max = provider_limits
    effective_min = max(local_min, provider_min)
    effective_max = min(capped_max, provider_max)
    if effective_max < effective_min:
        effective_max = effective_min
    return effective_min, effective_max


def order_total_price_dh(service: dict, quantity: int):
    """التكلفة بالدرهم: لكل وحدة مباشرة، أو السعر لكل 1000 × الكمية / 1000."""
    if service.get("price_per_unit"):
        return to_decimal(service["price"]) * to_decimal(quantity)
    total = (to_decimal(service["price"]) * to_decimal(quantity)) / to_decimal(1000)
    return to_decimal(total)
