"""Schema-level tests: request link, output length, bytes and endpoints of KV operations."""

from chakra.schema.protobuf.et_def_pb2 import (
    DATA_OP_KV_MGMT,
    DATA_OP_NODE,
    INFERENCE_LIFECYCLE_NODE,
    Node,
)
from chakra.schema.protobuf.kv_pb2 import KV_BACKING_CPU, KV_BACKING_GPU, KV_KIND_TIER

GLOBAL_OPS = ("batch_lookup_global", "batch_retrieve_global", "batch_store_global")
CHUNK_BYTES = 256 * 28 * 1024  # 256 tokens of Qwen2.5-1.5B-Instruct KV in bf16


def _roundtrip(n: Node) -> Node:
    return Node.FromString(n.SerializeToString())


def _kv_node(node_id: int, variant: str) -> Node:
    n = Node(id=node_id, type=DATA_OP_NODE)
    n.data_op.type = DATA_OP_KV_MGMT
    getattr(n.data_op.kv, variant).SetInParent()
    return n


def test_request_token_counts_roundtrip() -> None:
    n = Node(id=1, type=INFERENCE_LIFECYCLE_NODE)
    n.inference_lifecycle.request.input_token_count = 4128
    n.inference_lifecycle.request.output_token_count = 16
    r = _roundtrip(n).inference_lifecycle.request
    assert (r.input_token_count, r.output_token_count) == (4128, 16)


def test_kv_ops_reference_request_node() -> None:
    for variant in GLOBAL_OPS:
        n = _kv_node(2, variant)
        getattr(n.data_op.kv, variant).request_id = 1
        op = getattr(_roundtrip(n).data_op.kv, variant)
        assert op.HasField("request_id")
        assert op.request_id == 1


def test_request_id_absent_when_not_set() -> None:
    for variant in GLOBAL_OPS:
        op = getattr(_roundtrip(_kv_node(2, variant)).data_op.kv, variant)
        assert not op.HasField("request_id")


def test_retrieve_and_store_bytes_and_endpoints_roundtrip() -> None:
    for variant, src, dst in (
        ("batch_retrieve_global", KV_BACKING_CPU, KV_BACKING_GPU),
        ("batch_store_global", KV_BACKING_GPU, KV_BACKING_CPU),
    ):
        n = _kv_node(3, variant)
        op = getattr(n.data_op.kv, variant)
        op.chunk_count = 16
        op.bytes = 16 * CHUNK_BYTES
        op.src.kind, op.src.backing = KV_KIND_TIER, src
        op.dst.kind, op.dst.backing = KV_KIND_TIER, dst
        op = getattr(_roundtrip(n).data_op.kv, variant)
        assert op.bytes == 16 * CHUNK_BYTES
        assert (op.src.backing, op.dst.backing) == (src, dst)
