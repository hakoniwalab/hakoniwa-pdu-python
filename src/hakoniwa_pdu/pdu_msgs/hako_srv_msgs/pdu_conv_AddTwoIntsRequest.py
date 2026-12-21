
import struct
from .pdu_pytype_AddTwoIntsRequest import AddTwoIntsRequest
from ..pdu_utils import *
from .. import binary_io

# dependencies for the generated Python class



def pdu_to_py_AddTwoIntsRequest(binary_data: bytearray) -> AddTwoIntsRequest:
    py_obj = AddTwoIntsRequest()
    meta_parser = binary_io.PduMetaDataParser()
    meta = meta_parser.load_pdu_meta(binary_data)
    if meta is None:
        raise ValueError("Invalid PDU binary data: MetaData not found or corrupted")
    binary_read_recursive_AddTwoIntsRequest(meta, binary_data, py_obj, binary_io.PduMetaData.PDU_META_DATA_SIZE)
    return py_obj


def binary_read_recursive_AddTwoIntsRequest(meta: binary_io.PduMetaData, binary_data: bytearray, py_obj: AddTwoIntsRequest, base_off: int):
    # array_type: single 
    # data_type: primitive 
    # member_name: a 
    # type_name: int64 
    # offset: 0 size: 8 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 0, 8)
    py_obj.a = binary_io.binTovalue("int64", bin)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: b 
    # type_name: int64 
    # offset: 8 size: 8 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 8, 8)
    py_obj.b = binary_io.binTovalue("int64", bin)
    
    return py_obj


def py_to_pdu_AddTwoIntsRequest(py_obj: AddTwoIntsRequest) -> bytearray:
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer(binary_io.PduMetaData())
    binary_write_recursive_AddTwoIntsRequest(0, bw_container, base_allocator, py_obj)

    return build_pdu(base_allocator.to_array(), bw_container.heap_allocator.to_array(), 16)

def binary_write_recursive_AddTwoIntsRequest(parent_off: int, bw_container: BinaryWriterContainer, allocator, py_obj: AddTwoIntsRequest):
    # array_type: single 
    # data_type: primitive 
    # member_name: a 
    # type_name: int64 
    # offset: 0 size: 8 
    # array_len: 1
    type = "int64"
    off = 0

    
    bin = binary_io.typeTobin(type, py_obj.a)
    bin = get_binary(type, bin, 8)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: b 
    # type_name: int64 
    # offset: 8 size: 8 
    # array_len: 1
    type = "int64"
    off = 8

    
    bin = binary_io.typeTobin(type, py_obj.b)
    bin = get_binary(type, bin, 8)
    allocator.add(bin, expected_offset=parent_off + off)
    

if __name__ == "__main__":
    import sys
    import json

    def print_usage():
        print(f"Usage: python -m pdu.python.pdu_conv_AddTwoIntsRequest <read|write> [args...]")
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
        
        py_obj = pdu_to_py_AddTwoIntsRequest(binary_data)
        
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
        
        py_obj = AddTwoIntsRequest.from_json(json_str)
        
        binary_data = py_to_pdu_AddTwoIntsRequest(py_obj)

        with open(output_binary_filepath, "wb") as f:
            f.write(binary_data)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
