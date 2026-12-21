
import struct
from .pdu_pytype_AckermannStepRequest import AckermannStepRequest
from ..pdu_utils import *
from .. import binary_io

# dependencies for the generated Python class
from ..ackermann_msgs.pdu_conv_AckermannDrive import *



def pdu_to_py_AckermannStepRequest(binary_data: bytearray) -> AckermannStepRequest:
    py_obj = AckermannStepRequest()
    meta_parser = binary_io.PduMetaDataParser()
    meta = meta_parser.load_pdu_meta(binary_data)
    if meta is None:
        raise ValueError("Invalid PDU binary data: MetaData not found or corrupted")
    binary_read_recursive_AckermannStepRequest(meta, binary_data, py_obj, binary_io.PduMetaData.PDU_META_DATA_SIZE)
    return py_obj


def binary_read_recursive_AckermannStepRequest(meta: binary_io.PduMetaData, binary_data: bytearray, py_obj: AckermannStepRequest, base_off: int):
    # array_type: single 
    # data_type: primitive 
    # member_name: step 
    # type_name: uint64 
    # offset: 0 size: 8 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 0, 8)
    py_obj.step = binary_io.binTovalue("uint64", bin)
    
    # array_type: single 
    # data_type: struct 
    # member_name: drive 
    # type_name: ackermann_msgs/AckermannDrive 
    # offset: 8 size: 20 
    # array_len: 1

    tmp_py_obj = AckermannDrive()
    binary_read_recursive_AckermannDrive(meta, binary_data, tmp_py_obj, base_off + 8)
    py_obj.drive = tmp_py_obj
    
    # array_type: single 
    # data_type: primitive 
    # member_name: tire_friction 
    # type_name: float64 
    # offset: 32 size: 8 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 32, 8)
    py_obj.tire_friction = binary_io.binTovalue("float64", bin)
    
    return py_obj


def py_to_pdu_AckermannStepRequest(py_obj: AckermannStepRequest) -> bytearray:
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer(binary_io.PduMetaData())
    binary_write_recursive_AckermannStepRequest(0, bw_container, base_allocator, py_obj)

    return build_pdu(base_allocator.to_array(), bw_container.heap_allocator.to_array(), 40)

def binary_write_recursive_AckermannStepRequest(parent_off: int, bw_container: BinaryWriterContainer, allocator, py_obj: AckermannStepRequest):
    # array_type: single 
    # data_type: primitive 
    # member_name: step 
    # type_name: uint64 
    # offset: 0 size: 8 
    # array_len: 1
    type = "uint64"
    off = 0

    
    bin = binary_io.typeTobin(type, py_obj.step)
    bin = get_binary(type, bin, 8)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: struct 
    # member_name: drive 
    # type_name: ackermann_msgs/AckermannDrive 
    # offset: 8 size: 20 
    # array_len: 1
    type = "AckermannDrive"
    off = 8

    binary_write_recursive_AckermannDrive(parent_off + off, bw_container, allocator, py_obj.drive)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: tire_friction 
    # type_name: float64 
    # offset: 32 size: 8 
    # array_len: 1
    type = "float64"
    off = 32

    
    bin = binary_io.typeTobin(type, py_obj.tire_friction)
    bin = get_binary(type, bin, 8)
    allocator.add(bin, expected_offset=parent_off + off)
    

if __name__ == "__main__":
    import sys
    import json

    def print_usage():
        print(f"Usage: python -m pdu.python.pdu_conv_AckermannStepRequest <read|write> [args...]")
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
        
        py_obj = pdu_to_py_AckermannStepRequest(binary_data)
        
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
        
        py_obj = AckermannStepRequest.from_json(json_str)
        
        binary_data = py_to_pdu_AckermannStepRequest(py_obj)

        with open(output_binary_filepath, "wb") as f:
            f.write(binary_data)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
