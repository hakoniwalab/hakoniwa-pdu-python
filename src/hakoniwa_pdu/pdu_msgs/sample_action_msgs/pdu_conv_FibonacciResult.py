
import struct
from .pdu_pytype_FibonacciResult import FibonacciResult
from ..pdu_utils import *
from .. import binary_io

# dependencies for the generated Python class



def pdu_to_py_FibonacciResult(binary_data: bytearray) -> FibonacciResult:
    py_obj = FibonacciResult()
    meta_parser = binary_io.PduMetaDataParser()
    meta = meta_parser.load_pdu_meta(binary_data)
    if meta is None:
        raise ValueError("Invalid PDU binary data: MetaData not found or corrupted")
    binary_read_recursive_FibonacciResult(meta, binary_data, py_obj, binary_io.PduMetaData.PDU_META_DATA_SIZE)
    return py_obj


def binary_read_recursive_FibonacciResult(meta: binary_io.PduMetaData, binary_data: bytearray, py_obj: FibonacciResult, base_off: int):
    # array_type: varray 
    # data_type: primitive 
    # member_name: sequence 
    # type_name: int32 
    # offset: 0 size: 4 
    # array_len: 8

    array_size = binary_io.binTovalue("int32", binary_io.readBinary(binary_data, base_off + 0, 4))
    offset_from_heap = binary_io.binTovalue("int32", binary_io.readBinary(binary_data, base_off + 0 + 4, 4))
    one_elm_size = 4 
    array_value = binary_io.readBinary(binary_data, meta.heap_off + offset_from_heap, one_elm_size * array_size)
    
    py_obj.sequence = binary_io.binToArrayValues("int32", array_value)
    
    
    return py_obj


def py_to_pdu_FibonacciResult(py_obj: FibonacciResult) -> bytearray:
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer(binary_io.PduMetaData())
    binary_write_recursive_FibonacciResult(0, bw_container, base_allocator, py_obj)

    return build_pdu(base_allocator.to_array(), bw_container.heap_allocator.to_array(), 8)

def binary_write_recursive_FibonacciResult(parent_off: int, bw_container: BinaryWriterContainer, allocator, py_obj: FibonacciResult):
    # array_type: varray 
    # data_type: primitive 
    # member_name: sequence 
    # type_name: int32 
    # offset: 0 size: 4 
    # array_len: 8
    type = "int32"
    off = 0

    offset_from_heap = bw_container.heap_allocator.size()
    array_size = len(py_obj.sequence)
    a_b = array_size.to_bytes(4, byteorder='little')
    o_b = offset_from_heap.to_bytes(4, byteorder='little')
    allocator.add(a_b + o_b, expected_offset=parent_off + off)
    binary = binary_io.typeTobin_array(type, py_obj.sequence, 4)
    bw_container.heap_allocator.add(binary)
    

if __name__ == "__main__":
    import sys
    import json

    def print_usage():
        print(f"Usage: python -m pdu.python.pdu_conv_FibonacciResult <read|write> [args...]")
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
        
        py_obj = pdu_to_py_FibonacciResult(binary_data)
        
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
        
        py_obj = FibonacciResult.from_json(json_str)
        
        binary_data = py_to_pdu_FibonacciResult(py_obj)

        with open(output_binary_filepath, "wb") as f:
            f.write(binary_data)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
