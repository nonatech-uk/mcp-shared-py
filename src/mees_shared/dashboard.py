"""Dashboard registration background task."""

import asyncio
import logging

import httpx

log = logging.getLogger(__name__)

DEFAULT_DASHBOARD_URL = "http://dashboard:8000/api/v1/apps/register"


async def register_with_dashboard(
    label: str,
    href: str,
    icon: str,
    sort_order: int,
    registry_key: str,
    dashboard_url: str = DEFAULT_DASHBOARD_URL,
) -> None:
    """Background coroutine that periodically registers with the dashboard.

    Re-registers every 5 minutes, retries every 30 seconds on failure.
    Exits silently if registry_key is empty.
    """
    if not registry_key:
        return

    payload = {"label": label, "href": href, "icon": icon, "sort_order": sort_order}
    headers = {"Authorization": f"Bearer {registry_key}"}

    while True:
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    dashboard_url,
                    json=payload,
                    headers=headers,
                    timeout=5,
                )
                if resp.is_success:
                    log.info("Registered with dashboard")
                    await asyncio.sleep(300)
                    continue
                log.warning("Dashboard registration failed: %d", resp.status_code)
        except Exception as e:
            log.warning("Dashboard registration error: %s", e)
        await asyncio.sleep(30)
