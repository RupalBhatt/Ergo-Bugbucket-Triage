"""Pagination helpers for list endpoints."""


def paginate(items: list, page: int, page_size: int = 10) -> list:
    """Return one page of items. Pages are 1-indexed (page 1 is the first page)."""
    if page < 1 or page_size < 1:
        raise ValueError("page and page_size must be >= 1")
    start = page * page_size
    end = start + page_size
    return items[start:end]


def total_pages(item_count: int, page_size: int = 10) -> int:
    return (item_count + page_size - 1) // page_size
