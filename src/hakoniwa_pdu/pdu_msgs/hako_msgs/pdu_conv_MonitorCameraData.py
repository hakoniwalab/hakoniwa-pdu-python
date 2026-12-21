
import struct
from .pdu_pytype_MonitorCameraData import MonitorCameraData
from ..pdu_utils import *
from .. import binary_io

# dependencies for the generated Python class
from ..sensor_msgs.pdu_conv_CompressedImage import *



def pdu_to_py_MonitorCameraData(binary_data: bytearray) -> MonitorCameraData:
    py_obj = MonitorCameraData()
    meta_parser = binary_io.PduMetaDataParser()
    meta = meta_parser.load_pdu_meta(binary_data)
    if meta is None:
        raise ValueError("Invalid PDU binary data: MetaData not found or corrupted")
    binary_read_recursive_MonitorCameraData(meta, binary_data, py_obj, binary_io.PduMetaData.PDU_META_DATA_SIZE)
    return py_obj


def binary_read_recursive_MonitorCameraData(meta: binary_io.PduMetaData, binary_data: bytearray, py_obj: MonitorCameraData, base_off: int):
    # array_type: single 
    # data_type: primitive 
    # member_name: request_id 
    # type_name: int32 
    # offset: 0 size: 4 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 0, 4)
    py_obj.request_id = binary_io.binTovalue("int32", bin)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: image_data_length 
    # type_name: int32 
    # offset: 4 size: 4 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 4, 4)
    py_obj.image_data_length = binary_io.binTovalue("int32", bin)
    
    # array_type: single 
    # data_type: struct 
    # member_name: image 
    # type_name: sensor_msgs/CompressedImage 
    # offset: 8 size: 272 
    # array_len: 1

    tmp_py_obj = CompressedImage()
    binary_read_recursive_CompressedImage(meta, binary_data, tmp_py_obj, base_off + 8)
    py_obj.image = tmp_py_obj
    
    return py_obj


def py_to_pdu_MonitorCameraData(py_obj: MonitorCameraData) -> bytearray:
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer(binary_io.PduMetaData())
    binary_write_recursive_MonitorCameraData(0, bw_container, base_allocator, py_obj)

    return build_pdu(base_allocator.to_array(), bw_container.heap_allocator.to_array(), 280)

def binary_write_recursive_MonitorCameraData(parent_off: int, bw_container: BinaryWriterContainer, allocator, py_obj: MonitorCameraData):
    # array_type: single 
    # data_type: primitive 
    # member_name: request_id 
    # type_name: int32 
    # offset: 0 size: 4 
    # array_len: 1
    type = "int32"
    off = 0

    
    bin = binary_io.typeTobin(type, py_obj.request_id)
    bin = get_binary(type, bin, 4)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: image_data_length 
    # type_name: int32 
    # offset: 4 size: 4 
    # array_len: 1
    type = "int32"
    off = 4

    
    bin = binary_io.typeTobin(type, py_obj.image_data_length)
    bin = get_binary(type, bin, 4)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: struct 
    # member_name: image 
    # type_name: sensor_msgs/CompressedImage 
    # offset: 8 size: 272 
    # array_len: 1
    type = "CompressedImage"
    off = 8

    binary_write_recursive_CompressedImage(parent_off + off, bw_container, allocator, py_obj.image)
    

if __name__ == "__main__":
    import sys
    import json

    def print_usage():
        print(f"Usage: python -m pdu.python.pdu_conv_MonitorCameraData <read|write> [args...]")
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
        
        py_obj = pdu_to_py_MonitorCameraData(binary_data)
        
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
        
        py_obj = MonitorCameraData.from_json(json_str)
        
        binary_data = py_to_pdu_MonitorCameraData(py_obj)

        with open(output_binary_filepath, "wb") as f:
            f.write(binary_data)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
