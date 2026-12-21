import json
import struct
from pathlib import Path

import pytest

from hakoniwa_pdu.impl.hako_binary.binary_writer import binary_write
from hakoniwa_pdu.impl.hako_binary.offset_map import create_offmap
from hakoniwa_pdu.impl.pdu_channel_config import PduChannelConfig
from hakoniwa_pdu.impl.pdu_convertor import PduConvertor
from hakoniwa_pdu.pdu_msgs.hako_msgs.pdu_conv_SimpleStructVarray import (
    SimpleStructVarray,
    py_to_pdu_SimpleStructVarray,
)
from hakoniwa_pdu.pdu_msgs.hako_srv_msgs.pdu_conv_ServiceRequestHeader import (
    ServiceRequestHeader,
    pdu_to_py_ServiceRequestHeader,
    py_to_pdu_ServiceRequestHeader,
)
from hakoniwa_pdu.pdu_msgs.std_msgs.pdu_conv_UInt8 import UInt8, py_to_pdu_UInt8
from hakoniwa_pdu.pdu_msgs.std_msgs.pdu_conv_UInt8MultiArray import (
    UInt8MultiArray,
    pdu_to_py_UInt8MultiArray,
    py_to_pdu_UInt8MultiArray,
)


OFFSETS = Path(__file__).resolve().parent / "config/offset"


def metadata(heap_off, total_size):
    return struct.pack("<6I", 0x12345678, 1, 24, heap_off, total_size, 0)


@pytest.fixture
def convertor(tmp_path):
    types = {
        "octet": "std_msgs/UInt8",
        "header": "hako_srv_msgs/ServiceRequestHeader",
        "array": "std_msgs/UInt8MultiArray",
        "nested": "hako_msgs/SimpleStructVarray",
    }
    config = tmp_path / "alignment.json"
    config.write_text(json.dumps({"robots": [{
        "name": "Robot",
        "shm_pdu_writers": [
            {"org_name": name, "type": pdu_type, "channel_id": i, "pdu_size": 1024}
            for i, (name, pdu_type) in enumerate(types.items())
        ],
    }]}), encoding="utf-8")
    return PduConvertor(str(OFFSETS), PduChannelConfig(str(config)))


def test_one_byte_fixed_region(convertor):
    expected = metadata(32, 32) + bytes([171]) + bytes(7)
    message = UInt8.from_dict({"data": 171})

    assert py_to_pdu_UInt8(message) == expected
    assert convertor.convert_json_to_binary("Robot", "octet", {"data": 171}) == expected


def test_service_request_header(convertor):
    # The JSON keys deliberately differ from the offset order.
    values = {
        "status_poll_interval_msec": 100,
        "opcode": 2,
        "client_name": "client",
        "service_name": "RobotMode",
        "request_id": 0x10203040,
    }
    fixed = struct.pack("<I128s128sB3xi4x", 0x10203040, b"RobotMode", b"client", 2, 100)
    expected = metadata(296, 296) + fixed
    encoded = py_to_pdu_ServiceRequestHeader(ServiceRequestHeader.from_dict(values))

    assert encoded == expected
    assert pdu_to_py_ServiceRequestHeader(encoded).to_dict() == values
    assert convertor.convert_json_to_binary("Robot", "header", values) == expected
    assert convertor.offmap.get_pdu_size("hako_srv_msgs/ServiceRequestHeader") == 280


def test_partial_json_reserves_the_complete_fixed_region(convertor):
    expected = metadata(296, 296) + struct.pack("<I", 7) + bytes(268)
    assert convertor.convert_json_to_binary("Robot", "header", {"request_id": 7}) == expected


@pytest.mark.parametrize("dim_count,data,padded_heap_size", [
    (0, [], 0),
    (1, [], 136),
    (1, [17], 144),
    (2, [17, 34], 280),
    (0, list(range(8)), 8),
    (0, list(range(9)), 16),
])
def test_uint8_multi_array(convertor, dim_count, data, padded_heap_size):
    dims = [
        {"label": "x", "size": 2, "stride": 2},
        {"label": "y", "size": 3, "stride": 6},
    ][:dim_count]
    values = {"data": data, "layout": {"data_offset": 5, "dim": dims}}

    fixed = struct.pack("<iiIii4x", dim_count, 0, 5, len(data), 136 * dim_count)
    heap = b"".join(struct.pack("<128sII", dim["label"].encode(), dim["size"], dim["stride"])
                    for dim in dims) + bytes(data)
    expected = metadata(48, 48 + padded_heap_size) + fixed + heap + bytes(padded_heap_size - len(heap))
    encoded = py_to_pdu_UInt8MultiArray(UInt8MultiArray.from_dict(values))

    assert encoded == expected
    assert list(pdu_to_py_UInt8MultiArray(encoded).data) == data
    assert convertor.convert_json_to_binary("Robot", "array", values) == expected


def test_nested_struct_varray_keeps_heap_offsets_packed(convertor):
    values = {
        "data": [
            {"p_mem1": 11, "data": [7], "fixed_array": []},
            {"p_mem1": 22, "data": [8, 9], "fixed_array": []},
        ],
        "fixed_array": [],
        "varray_str": [],
        "fixed_str": ["first", "second"],
        "aaa": 42,
    }
    fixed = bytearray(400)
    struct.pack_into("<i128s128s", fixed, 0, 42, b"first", b"second")
    struct.pack_into("<ii", fixed, 388, 2, 0)
    heap = bytearray(56)
    # Reserve two 24-byte element bodies, followed by the three payload bytes.
    struct.pack_into("<ii", heap, 0, 1, 48)
    struct.pack_into("<i", heap, 20, 11)
    struct.pack_into("<ii", heap, 24, 2, 49)
    struct.pack_into("<i", heap, 44, 22)
    heap[48:51] = bytes([7, 8, 9])
    expected = metadata(424, 480) + fixed + heap

    assert py_to_pdu_SimpleStructVarray(SimpleStructVarray.from_dict(values)) == expected
    assert convertor.convert_json_to_binary("Robot", "nested", values) == expected


def test_custom_empty_request_packet(tmp_path):
    # A custom service request can have a 268-byte header and a one-byte body,
    # as in Registry Issue #48, without a bundled generated message type.
    package = tmp_path / "test_msgs"
    package.mkdir()
    (package / "ServiceRequestHeader.offset").write_bytes(
        (OFFSETS / "hako_srv_msgs/ServiceRequestHeader.offset").read_bytes())
    (package / "EmptyBody.offset").write_text("single:primitive:hako_dummy:uint8:0:1\n", encoding="utf-8")
    (package / "EmptyRequestPacket.offset").write_text(
        "single:struct:header:ServiceRequestHeader:0:268\n"
        "single:struct:body:EmptyBody:268:1\n", encoding="utf-8")
    offmap = create_offmap(str(tmp_path))
    binary = bytearray(1328)
    binary_write(offmap, binary, {"header": {"request_id": 7}, "body": {"hako_dummy": 0}},
                 "test_msgs/EmptyRequestPacket")

    assert binary == metadata(296, 296) + struct.pack("<I", 7) + bytes(268)
