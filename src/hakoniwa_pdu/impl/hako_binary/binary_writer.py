#!/usr/bin/python
# -*- coding: utf-8 -*-
import json
import sys

from ...pdu_msgs.pdu_utils import DynamicAllocator, build_pdu, get_binary
from . import binary_io
from . import offset_parser
from . import offset_map

class BinaryWriterContainer:
    def __init__(self):
        self.heap_allocator = DynamicAllocator(True)
        self.meta = binary_io.PduMetaData()
        self.meta.set_empty()

def binary_write(offmap, binary_data, json_data, typename):
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer()
    binary_write_recursive(0, bw_container, offmap, base_allocator, json_data, typename)

    fixed_base_size = offset_parser.get_aligned_base_data_size(offmap.get(typename))
    binary_data[:] = build_pdu(
        base_allocator.to_array(), bw_container.heap_allocator.to_array(), fixed_base_size
    )

def binary_write_recursive(parent_off: int, bw_container: BinaryWriterContainer, offmap, allocator, json_data, typename):
    lines = offmap.get(typename)
    # Visit fields in their defined order so JSON key order cannot change heap offsets.
    for line in lines:
        key = offset_parser.member_name(line)
        if key not in json_data:
            continue
        type = offset_parser.member_type(line)
        off = offset_parser.member_off(line)
        #print(f"key: {key} type: {type} off: {off} line: {line}")
        if offset_parser.is_primitive(line):
            if offset_parser.is_single(line):
                bin = binary_io.typeTobin(type, json_data[key])
                bin = get_binary(type, bin, offset_parser.member_size(line))
                # print(f"{type} {key} = {json_data[key]} : bin: {bin} size: {offset_parser.member_size(line)} bin_size: {len(bin)}")
                allocator.add(bin, expected_offset=parent_off + off)
            elif offset_parser.is_array(line):
                elm_size = offset_parser.member_size(line)
                array_size = offset_parser.array_size(line)
                one_elm_size = int(elm_size / array_size)
                #for i, elm in enumerate(json_data[key]):
                #    bin = binary_io.typeTobin(type, elm)
                #    bin = get_binary(type, bin, one_elm_size)
                #    allocator.add(bin, expected_offset=(parent_off + off + i * one_elm_size))
                binary = binary_io.typeTobin_array(type, json_data[key], one_elm_size)
                allocator.add(binary, expected_offset=(parent_off + off))
            else:  # varray
                offset_from_heap = bw_container.heap_allocator.size()
                array_size = len(json_data[key])
                #print(f"varray: {key} array_size: {array_size} offset_from_heap: {offset_from_heap}")
                #for i, elm in enumerate(json_data[key]):
                #    bin = binary_io.typeTobin(type, elm)
                #    bin = get_binary(type, bin, offset_parser.member_size(line))
                #    bw_container.heap_allocator.add(bin, expected_offset=0)
                binary = binary_io.typeTobin_array(type, json_data[key], offset_parser.member_size(line))
                bw_container.heap_allocator.add(binary)
                a_b = array_size.to_bytes(4, byteorder='little')
                o_b = offset_from_heap.to_bytes(4, byteorder='little')
                allocator.add(a_b + o_b, expected_offset=parent_off + off)
        else:
            if offset_parser.is_single(line):
                binary_write_recursive(parent_off + off, bw_container, offmap, allocator, json_data[key], type)
            elif offset_parser.is_array(line):
                for i, elm in enumerate(json_data[key]):
                    elm_size = offset_parser.member_size(line)
                    array_size = offset_parser.array_size(line)
                    one_elm_size = int(elm_size / array_size)
                    binary_write_recursive((parent_off + off + i * one_elm_size), bw_container, offmap, allocator, elm, type)
            else:  # varray
                offset_from_heap = bw_container.heap_allocator.size()
                array_size = len(json_data[key])
                one_elm_size = offset_parser.member_size(line)
                # Reserve all element bodies before writing their nested heap payloads.
                bw_container.heap_allocator.add(bytearray(array_size * one_elm_size))
                for i, elm in enumerate(json_data[key]):
                    binary_write_recursive(offset_from_heap + i * one_elm_size, bw_container, offmap, bw_container.heap_allocator, elm, type)
                a_b = array_size.to_bytes(4, byteorder='little')
                o_b = offset_from_heap.to_bytes(4, byteorder='little')
                allocator.add(a_b + o_b, expected_offset=parent_off + off)

if __name__ == "__main__":
    if len(sys.argv) != 5:
        print("Usage: binary_writer.py <offset_path> <typename> <binary_def_json> <outfile>")
        sys.exit()

    offset_path=sys.argv[1] 
    typename=sys.argv[2]
    binary_def_json=sys.argv[3]
    outfile=sys.argv[4]
    offmap = offset_map.create_offmap(offset_path)

    json_open = open(binary_def_json, 'r')
    base_json_data = json.load(json_open)
    binary_data = bytearray()
    binary_write(offmap, binary_data, base_json_data, typename)

    with open(outfile, 'wb') as f:
        f.write(binary_data)
