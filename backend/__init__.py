"""Backend package for LifeOps AI."""

import logging
import sys
import types

logger = logging.getLogger(__name__)


def _install_msgpack_fallback() -> None:
    """Use the pure-Python msgpack implementation if Windows blocks ormsgpack."""
    try:
        import ormsgpack  # noqa: F401
        return
    except ImportError as exc:
        if (
            exc.name != "ormsgpack"
            or not exc.path
            or not str(exc.path).lower().endswith(".pyd")
        ):
            raise

    from msgpack import fallback as msgpack

    class MsgpackEncodeError(TypeError):
        pass

    fallback = types.ModuleType("ormsgpack")
    fallback.Ext = msgpack.ExtType
    fallback.MsgpackEncodeError = MsgpackEncodeError
    fallback.OPT_NON_STR_KEYS = 1
    fallback.OPT_PASSTHROUGH_DATACLASS = 2
    fallback.OPT_PASSTHROUGH_DATETIME = 4
    fallback.OPT_PASSTHROUGH_ENUM = 8
    fallback.OPT_PASSTHROUGH_UUID = 16
    fallback.OPT_REPLACE_SURROGATES = 32

    def packb(value, default=None, option=0):
        def encode_default(item):
            if isinstance(item, tuple):
                return list(item)
            if default is not None:
                return default(item)
            raise TypeError(f"Object of type {type(item).__name__} is not serializable")

        try:
            return msgpack.Packer(
                default=encode_default,
                use_bin_type=True,
                strict_types=True,
                unicode_errors="replace",
            ).pack(value)
        except (TypeError, ValueError, OverflowError) as error:
            raise MsgpackEncodeError(str(error)) from error

    def unpackb(value, ext_hook=None, option=0):
        return msgpack.unpackb(
            value,
            raw=False,
            ext_hook=ext_hook,
            strict_map_key=not bool(option & fallback.OPT_NON_STR_KEYS),
            unicode_errors="replace",
        )

    fallback.packb = packb
    fallback.unpackb = unpackb
    sys.modules["ormsgpack"] = fallback
    logger.warning(
        "Windows blocked the ormsgpack extension; using the pure-Python msgpack fallback."
    )


_install_msgpack_fallback()

# Ensure opentelemetry gRPC exporter stub is registered to avoid Windows Smart App Control cygrpc DLL blocks
if "opentelemetry.exporter.otlp.proto.grpc.trace_exporter" not in sys.modules:
    _mock_module = types.ModuleType("opentelemetry.exporter.otlp.proto.grpc.trace_exporter")
    _mock_module.OTLPSpanExporter = None
    sys.modules["opentelemetry.exporter.otlp.proto.grpc.trace_exporter"] = _mock_module
