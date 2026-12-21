
import struct
from .pdu_pytype_CameraCaptureImageRequest import CameraCaptureImageRequest
from ..pdu_utils import *
from .. import binary_io

# dependencies for the generated Python class



def pdu_to_py_CameraCaptureImageRequest(binary_data: bytearray) -> CameraCaptureImageRequest:
    py_obj = CameraCaptureImageRequest()
    meta_parser = binary_io.PduMetaDataParser()
    meta = meta_parser.load_pdu_meta(binary_data)
    if meta is None:
        raise ValueError("Invalid PDU binary data: MetaData not found or corrupted")
    binary_read_recursive_CameraCaptureImageRequest(meta, binary_data, py_obj, binary_io.PduMetaData.PDU_META_DATA_SIZE)
    return py_obj


def binary_read_recursive_CameraCaptureImageRequest(meta: binary_io.PduMetaData, binary_data: bytearray, py_obj: CameraCaptureImageRequest, base_off: int):
    # array_type: single 
    # data_type: primitive 
    # member_name: drone_name 
    # type_name: string 
    # offset: 0 size: 128 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 0, 128)
    py_obj.drone_name = binary_io.binTovalue("string", bin)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: image_type 
    # type_name: string 
    # offset: 128 size: 128 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 128, 128)
    py_obj.image_type = binary_io.binTovalue("string", bin)
    
    return py_obj


def py_to_pdu_CameraCaptureImageRequest(py_obj: CameraCaptureImageRequest) -> bytearray:
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer(binary_io.PduMetaData())
    binary_write_recursive_CameraCaptureImageRequest(0, bw_container, base_allocator, py_obj)

    return build_pdu(base_allocator.to_array(), bw_container.heap_allocator.to_array(), 256)

def binary_write_recursive_CameraCaptureImageRequest(parent_off: int, bw_container: BinaryWriterContainer, allocator, py_obj: CameraCaptureImageRequest):
    # array_type: single 
    # data_type: primitive 
    # member_name: drone_name 
    # type_name: string 
    # offset: 0 size: 128 
    # array_len: 1
    type = "string"
    off = 0

    
    bin = binary_io.typeTobin(type, py_obj.drone_name)
    bin = get_binary(type, bin, 128)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: image_type 
    # type_name: string 
    # offset: 128 size: 128 
    # array_len: 1
    type = "string"
    off = 128

    
    bin = binary_io.typeTobin(type, py_obj.image_type)
    bin = get_binary(type, bin, 128)
    allocator.add(bin, expected_offset=parent_off + off)
    

if __name__ == "__main__":
    import sys
    import json

    def print_usage():
        print(f"Usage: python -m pdu.python.pdu_conv_CameraCaptureImageRequest <read|write> [args...]")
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
        
        py_obj = pdu_to_py_CameraCaptureImageRequest(binary_data)
        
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
        
        py_obj = CameraCaptureImageRequest.from_json(json_str)
        
        binary_data = py_to_pdu_CameraCaptureImageRequest(py_obj)

        with open(output_binary_filepath, "wb") as f:
            f.write(binary_data)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
