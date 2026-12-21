
import struct
from .pdu_pytype_LightState import LightState
from ..pdu_utils import *
from .. import binary_io

# dependencies for the generated Python class



def pdu_to_py_LightState(binary_data: bytearray) -> LightState:
    py_obj = LightState()
    meta_parser = binary_io.PduMetaDataParser()
    meta = meta_parser.load_pdu_meta(binary_data)
    if meta is None:
        raise ValueError("Invalid PDU binary data: MetaData not found or corrupted")
    binary_read_recursive_LightState(meta, binary_data, py_obj, binary_io.PduMetaData.PDU_META_DATA_SIZE)
    return py_obj


def binary_read_recursive_LightState(meta: binary_io.PduMetaData, binary_data: bytearray, py_obj: LightState, base_off: int):
    # array_type: single 
    # data_type: primitive 
    # member_name: source 
    # type_name: string 
    # offset: 0 size: 128 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 0, 128)
    py_obj.source = binary_io.binTovalue("string", bin)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: mode 
    # type_name: uint8 
    # offset: 128 size: 1 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 128, 1)
    py_obj.mode = binary_io.binTovalue("uint8", bin)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: luminous_intensity_scale 
    # type_name: float64 
    # offset: 136 size: 8 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 136, 8)
    py_obj.luminous_intensity_scale = binary_io.binTovalue("float64", bin)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: is_lit 
    # type_name: bool 
    # offset: 144 size: 4 
    # array_len: 1

    
    bin = binary_io.readBinary(binary_data, base_off + 144, 4)
    py_obj.is_lit = binary_io.binTovalue("bool", bin)
    
    return py_obj


def py_to_pdu_LightState(py_obj: LightState) -> bytearray:
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer(binary_io.PduMetaData())
    binary_write_recursive_LightState(0, bw_container, base_allocator, py_obj)

    return build_pdu(base_allocator.to_array(), bw_container.heap_allocator.to_array(), 152)

def binary_write_recursive_LightState(parent_off: int, bw_container: BinaryWriterContainer, allocator, py_obj: LightState):
    # array_type: single 
    # data_type: primitive 
    # member_name: source 
    # type_name: string 
    # offset: 0 size: 128 
    # array_len: 1
    type = "string"
    off = 0

    
    bin = binary_io.typeTobin(type, py_obj.source)
    bin = get_binary(type, bin, 128)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: mode 
    # type_name: uint8 
    # offset: 128 size: 1 
    # array_len: 1
    type = "uint8"
    off = 128

    
    bin = binary_io.typeTobin(type, py_obj.mode)
    bin = get_binary(type, bin, 1)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: luminous_intensity_scale 
    # type_name: float64 
    # offset: 136 size: 8 
    # array_len: 1
    type = "float64"
    off = 136

    
    bin = binary_io.typeTobin(type, py_obj.luminous_intensity_scale)
    bin = get_binary(type, bin, 8)
    allocator.add(bin, expected_offset=parent_off + off)
    
    # array_type: single 
    # data_type: primitive 
    # member_name: is_lit 
    # type_name: bool 
    # offset: 144 size: 4 
    # array_len: 1
    type = "bool"
    off = 144

    
    bin = binary_io.typeTobin(type, py_obj.is_lit)
    bin = get_binary(type, bin, 4)
    allocator.add(bin, expected_offset=parent_off + off)
    

if __name__ == "__main__":
    import sys
    import json

    def print_usage():
        print(f"Usage: python -m pdu.python.pdu_conv_LightState <read|write> [args...]")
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
        
        py_obj = pdu_to_py_LightState(binary_data)
        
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
        
        py_obj = LightState.from_json(json_str)
        
        binary_data = py_to_pdu_LightState(py_obj)

        with open(output_binary_filepath, "wb") as f:
            f.write(binary_data)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
