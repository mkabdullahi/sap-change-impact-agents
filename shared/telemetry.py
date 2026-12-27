"""Opt-in OpenTelemetry setup (disabled locally to avoid GCP credential errors)."""

from __future__ import annotations

import logging
import os

logger = logging.getLogger(__name__)


def configure_telemetry(service_name: str) -> bool:
    """Enable Cloud Trace export only when ENABLE_CLOUD_TRACE=true."""
    if os.environ.get("ENABLE_CLOUD_TRACE", "false").lower() != "true":
        return False
    try:
        from opentelemetry import trace
        from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor

        provider = TracerProvider()
        provider.add_span_processor(BatchSpanProcessor(CloudTraceSpanExporter()))
        trace.set_tracer_provider(provider)
        logger.info("Cloud Trace enabled for %s", service_name)
        return True
    except Exception as exc:  # noqa: BLE001  # pragma: no cover - optional cloud path
        logger.warning("Cloud Trace unavailable for %s: %s", service_name, exc)
        return False
