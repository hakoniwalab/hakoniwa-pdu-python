
import struct
from .pdu_pytype_MapMetaData import MapMetaData
from ..pdu_utils import *
from .. import binary_io

# dependencies for the generated Python class
from ..builtin_interfaces.pdu_conv_Time import *
from ..geometry_msgs.pdu_conv_Pose import *



def pdu_to_py_MapMetaData(binary_data: bytearray) -> MapMetaData:
    py_obj = MapMetaData()
    meta_parser = binary_io.PduMetaDataParser()
    meta = meta_parser.load_pdu_meta(binary_data)
    if meta is None:
        raise ValueError("Invalid PDU binary data: MetaData not found or corrupted")
    binary_read_recursive_MapMetaData(meta, binary_data, py_obj, binary_io.PduMetaData.PDU_META_DATA_SIZE)
    return py_obj


def binary_read_recursive_MapMetaData(meta: binary_io.PduMetaData, binary_data: bytearray, py_obj: MapMetaData, base_off: int):
    # array_type: single 
    # data_type: struct 
    # member_name: map_load_time 
    # type_name: builtin_interfaces/Time 
    # offset: 0 size: 8 
    # array_len: 1

    tmp_py_obj = Time()
    binary_read_recursive_Time(meta, binary_data, tmp_py_obj, base_off + 0)
    py_obj.map_load_time = tmp_py_obj
    
    # array_type: single 
    # data_type: primitive 
    # member_name: resolution 
    # type_name: float32 
    # offset: 8 size: 4 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 8, 4)
    py_obj.resolution = binary_io.binTovalue("float32", bin)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: width 
    # type_name: uint32 
    # offset: 12 size: 4 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 12, 4)
    py_obj.width = binary_io.binTovalue("uint32", bin)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: height 
    # type_name: uint32 
    # offset: 16 size: 4 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 16, 4)
    py_obj.height = binary_io.binTovalue("uint32", bin)
    
    # array_type: single 
    # data_type: struct 
    # member_name: origin 
    # type_name: geometry_msgs/Pose 
    # offset: 24 size: 56 
    # array_len: 1

    tmp_py_obj = Pose()
    binary_read_recursive_Pose(meta, binary_data, tmp_py_obj, base_off + 24)
    py_obj.origin = tmp_py_obj
    
    return py_obj


def py_to_pdu_MapMetaData(py_obj: MapMetaData) -> bytearray:
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer(binary_io.PduMetaData())
    binary_write_recursive_MapMetaData(0, bw_container, base_allocator, py_obj)

    return build_pdu(base_allocator.to_array(), bw_container.heap_allocator.to_array(), 80)

def binary_write_recursive_MapMetaData(parent_off: int, bw_container: BinaryWriterContainer, allocator, py_obj: MapMetaData):
    # array_type: single 
    # data_type: struct 
    # member_name: map_load_time 
    # type_name: builtin_interfaces/Time 
    # offset: 0 size: 8 
    # array_len: 1
    type = "Time"
    off = 0

    binary_write_recursive_Time(parent_off + off, bw_container, allocator, py_obj.map_load_time)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: resolution 
    # type_name: float32 
    # offset: 8 size: 4 
    # array_len: 1
    type = "float32"
    off = 8

    
    bin = binary_io.typeTobin(type, py_obj.resolution)
    bin = get_binary(type, bin, 4)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: width 
    # type_name: uint32 
    # offset: 12 size: 4 
    # array_len: 1
    type = "uint32"
    off = 12

    
    bin = binary_io.typeTobin(type, py_obj.width)
    bin = get_binary(type, bin, 4)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: height 
    # type_name: uint32 
    # offset: 16 size: 4 
    # array_len: 1
    type = "uint32"
    off = 16

    
    bin = binary_io.typeTobin(type, py_obj.height)
    bin = get_binary(type, bin, 4)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: struct 
    # member_name: origin 
    # type_name: geometry_msgs/Pose 
    # offset: 24 size: 56 
    # array_len: 1
    type = "Pose"
    off = 24

    binary_write_recursive_Pose(parent_off + off, bw_container, allocator, py_obj.origin)
    

if __name__ == "__main__":
    import sys
    import json

    def print_usage():
        print(f"Usage: python -m pdu.python.pdu_conv_MapMetaData <read|write> [args...]")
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
        
        py_obj = pdu_to_py_MapMetaData(binary_data)
        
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
        
        py_obj = MapMetaData.from_json(json_str)
        
        binary_data = py_to_pdu_MapMetaData(py_obj)

        with open(output_binary_filepath, "wb") as f:
            f.write(binary_data)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
