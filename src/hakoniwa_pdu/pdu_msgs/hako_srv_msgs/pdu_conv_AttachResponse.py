
import struct
from .pdu_pytype_AttachResponse import AttachResponse
from ..pdu_utils import *
from .. import binary_io

# dependencies for the generated Python class
from ..hako_srv_msgs.pdu_conv_LogicalTime import *



def pdu_to_py_AttachResponse(binary_data: bytearray) -> AttachResponse:
    py_obj = AttachResponse()
    meta_parser = binary_io.PduMetaDataParser()
    meta = meta_parser.load_pdu_meta(binary_data)
    if meta is None:
        raise ValueError("Invalid PDU binary data: MetaData not found or corrupted")
    binary_read_recursive_AttachResponse(meta, binary_data, py_obj, binary_io.PduMetaData.PDU_META_DATA_SIZE)
    return py_obj


def binary_read_recursive_AttachResponse(meta: binary_io.PduMetaData, binary_data: bytearray, py_obj: AttachResponse, base_off: int):
    # array_type: single 
    # data_type: primitive 
    # member_name: result_code 
    # type_name: uint32 
    # offset: 0 size: 4 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 0, 4)
    py_obj.result_code = binary_io.binTovalue("uint32", bin)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: session_id 
    # type_name: uint64 
    # offset: 8 size: 8 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 8, 8)
    py_obj.session_id = binary_io.binTovalue("uint64", bin)
    
    # array_type: single 
    # data_type: struct 
    # member_name: world_time 
    # type_name: LogicalTime 
    # offset: 16 size: 16 
    # array_len: 1

    tmp_py_obj = LogicalTime()
    binary_read_recursive_LogicalTime(meta, binary_data, tmp_py_obj, base_off + 16)
    py_obj.world_time = tmp_py_obj
    
    # array_type: single 
    # data_type: primitive 
    # member_name: delta_asset_tick 
    # type_name: uint64 
    # offset: 32 size: 8 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 32, 8)
    py_obj.delta_asset_tick = binary_io.binTovalue("uint64", bin)
    
    return py_obj


def py_to_pdu_AttachResponse(py_obj: AttachResponse) -> bytearray:
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer(binary_io.PduMetaData())
    binary_write_recursive_AttachResponse(0, bw_container, base_allocator, py_obj)

    return build_pdu(base_allocator.to_array(), bw_container.heap_allocator.to_array(), 40)

def binary_write_recursive_AttachResponse(parent_off: int, bw_container: BinaryWriterContainer, allocator, py_obj: AttachResponse):
    # array_type: single 
    # data_type: primitive 
    # member_name: result_code 
    # type_name: uint32 
    # offset: 0 size: 4 
    # array_len: 1
    type = "uint32"
    off = 0

    
    bin = binary_io.typeTobin(type, py_obj.result_code)
    bin = get_binary(type, bin, 4)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: session_id 
    # type_name: uint64 
    # offset: 8 size: 8 
    # array_len: 1
    type = "uint64"
    off = 8

    
    bin = binary_io.typeTobin(type, py_obj.session_id)
    bin = get_binary(type, bin, 8)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: struct 
    # member_name: world_time 
    # type_name: LogicalTime 
    # offset: 16 size: 16 
    # array_len: 1
    type = "LogicalTime"
    off = 16

    binary_write_recursive_LogicalTime(parent_off + off, bw_container, allocator, py_obj.world_time)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: delta_asset_tick 
    # type_name: uint64 
    # offset: 32 size: 8 
    # array_len: 1
    type = "uint64"
    off = 32

    
    bin = binary_io.typeTobin(type, py_obj.delta_asset_tick)
    bin = get_binary(type, bin, 8)
    allocator.add(bin, expected_offset=parent_off + off)
    

if __name__ == "__main__":
    import sys
    import json

    def print_usage():
        print(f"Usage: python -m pdu.python.pdu_conv_AttachResponse <read|write> [args...]")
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
        
        py_obj = pdu_to_py_AttachResponse(binary_data)
        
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
        
        py_obj = AttachResponse.from_json(json_str)
        
        binary_data = py_to_pdu_AttachResponse(py_obj)

        with open(output_binary_filepath, "wb") as f:
            f.write(binary_data)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
