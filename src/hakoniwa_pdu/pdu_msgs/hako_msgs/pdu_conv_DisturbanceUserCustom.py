
import struct
from .pdu_pytype_DisturbanceUserCustom import DisturbanceUserCustom
from ..pdu_utils import *
from .. import binary_io

# dependencies for the generated Python class



def pdu_to_py_DisturbanceUserCustom(binary_data: bytearray) -> DisturbanceUserCustom:
    py_obj = DisturbanceUserCustom()
    meta_parser = binary_io.PduMetaDataParser()
    meta = meta_parser.load_pdu_meta(binary_data)
    if meta is None:
        raise ValueError("Invalid PDU binary data: MetaData not found or corrupted")
    binary_read_recursive_DisturbanceUserCustom(meta, binary_data, py_obj, binary_io.PduMetaData.PDU_META_DATA_SIZE)
    return py_obj


def binary_read_recursive_DisturbanceUserCustom(meta: binary_io.PduMetaData, binary_data: bytearray, py_obj: DisturbanceUserCustom, base_off: int):
    # array_type: varray 
    # data_type: primitive 
    # member_name: data 
    # type_name: float64 
    # offset: 0 size: 8 
    # array_len: 8

    array_size = binary_io.binTovalue("int32", binary_io.readBinary(binary_data, base_off + 0, 4))
    offset_from_heap = binary_io.binTovalue("int32", binary_io.readBinary(binary_data, base_off + 0 + 4, 4))
    one_elm_size = 8 
    array_value = binary_io.readBinary(binary_data, meta.heap_off + offset_from_heap, one_elm_size * array_size)
    
    py_obj.data = binary_io.binToArrayValues("float64", array_value)
    
    
    return py_obj


def py_to_pdu_DisturbanceUserCustom(py_obj: DisturbanceUserCustom) -> bytearray:
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer(binary_io.PduMetaData())
    binary_write_recursive_DisturbanceUserCustom(0, bw_container, base_allocator, py_obj)

    return build_pdu(base_allocator.to_array(), bw_container.heap_allocator.to_array(), 8)

def binary_write_recursive_DisturbanceUserCustom(parent_off: int, bw_container: BinaryWriterContainer, allocator, py_obj: DisturbanceUserCustom):
    # array_type: varray 
    # data_type: primitive 
    # member_name: data 
    # type_name: float64 
    # offset: 0 size: 8 
    # array_len: 8
    type = "float64"
    off = 0

    offset_from_heap = bw_container.heap_allocator.size()
    array_size = len(py_obj.data)
    a_b = array_size.to_bytes(4, byteorder='little')
    o_b = offset_from_heap.to_bytes(4, byteorder='little')
    allocator.add(a_b + o_b, expected_offset=parent_off + off)
    binary = binary_io.typeTobin_array(type, py_obj.data, 8)
    bw_container.heap_allocator.add(binary)
    

if __name__ == "__main__":
    import sys
    import json

    def print_usage():
        print(f"Usage: python -m pdu.python.pdu_conv_DisturbanceUserCustom <read|write> [args...]")
        print(f"  read <input_binary_file> <output_json_file>")
        print(f"  write <input_json_file> <output_binary_file>")

    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)

    command = sys.argv[1]

    if command == "read":
        if len(sys.argv) != 4:
            print_usage()
            sys.exit(1)
        
        binary_filepath = sys.argv[2]
        output_json_filepath = sys.argv[3]

        with open(binary_filepath, "rb") as f:
            binary_data = bytearray(f.read())
        
        py_obj = pdu_to_py_DisturbanceUserCustom(binary_data)
        
        with open(output_json_filepath, "w") as f:
            f.write(py_obj.to_json())

    elif command == "write":
        if len(sys.argv) != 4:
            print_usage()
            sys.exit(1)

        input_json_filepath = sys.argv[2]
        output_binary_filepath = sys.argv[3]

        with open(input_json_filepath, "r") as f:
            json_str = f.read()
        
        py_obj = DisturbanceUserCustom.from_json(json_str)
        
        binary_data = py_to_pdu_DisturbanceUserCustom(py_obj)

        with open(output_binary_filepath, "wb") as f:
            f.write(binary_data)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
