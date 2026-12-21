
import struct
from .pdu_pytype_AccelWithCovarianceStamped import AccelWithCovarianceStamped
from ..pdu_utils import *
from .. import binary_io

# dependencies for the generated Python class
from ..std_msgs.pdu_conv_Header import *
from ..geometry_msgs.pdu_conv_AccelWithCovariance import *



def pdu_to_py_AccelWithCovarianceStamped(binary_data: bytearray) -> AccelWithCovarianceStamped:
    py_obj = AccelWithCovarianceStamped()
    meta_parser = binary_io.PduMetaDataParser()
    meta = meta_parser.load_pdu_meta(binary_data)
    if meta is None:
        raise ValueError("Invalid PDU binary data: MetaData not found or corrupted")
    binary_read_recursive_AccelWithCovarianceStamped(meta, binary_data, py_obj, binary_io.PduMetaData.PDU_META_DATA_SIZE)
    return py_obj


def binary_read_recursive_AccelWithCovarianceStamped(meta: binary_io.PduMetaData, binary_data: bytearray, py_obj: AccelWithCovarianceStamped, base_off: int):
    # array_type: single 
    # data_type: struct 
    # member_name: header 
    # type_name: std_msgs/Header 
    # offset: 0 size: 136 
    # array_len: 1

    tmp_py_obj = Header()
    binary_read_recursive_Header(meta, binary_data, tmp_py_obj, base_off + 0)
    py_obj.header = tmp_py_obj
    
    # array_type: single 
    # data_type: struct 
    # member_name: accel 
    # type_name: AccelWithCovariance 
    # offset: 136 size: 336 
    # array_len: 1

    tmp_py_obj = AccelWithCovariance()
    binary_read_recursive_AccelWithCovariance(meta, binary_data, tmp_py_obj, base_off + 136)
    py_obj.accel = tmp_py_obj
    
    return py_obj


def py_to_pdu_AccelWithCovarianceStamped(py_obj: AccelWithCovarianceStamped) -> bytearray:
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer(binary_io.PduMetaData())
    binary_write_recursive_AccelWithCovarianceStamped(0, bw_container, base_allocator, py_obj)

    return build_pdu(base_allocator.to_array(), bw_container.heap_allocator.to_array(), 472)

def binary_write_recursive_AccelWithCovarianceStamped(parent_off: int, bw_container: BinaryWriterContainer, allocator, py_obj: AccelWithCovarianceStamped):
    # array_type: single 
    # data_type: struct 
    # member_name: header 
    # type_name: std_msgs/Header 
    # offset: 0 size: 136 
    # array_len: 1
    type = "Header"
    off = 0

    binary_write_recursive_Header(parent_off + off, bw_container, allocator, py_obj.header)
    
    # array_type: single 
    # data_type: struct 
    # member_name: accel 
    # type_name: AccelWithCovariance 
    # offset: 136 size: 336 
    # array_len: 1
    type = "AccelWithCovariance"
    off = 136

    binary_write_recursive_AccelWithCovariance(parent_off + off, bw_container, allocator, py_obj.accel)
    

if __name__ == "__main__":
    import sys
    import json

    def print_usage():
        print(f"Usage: python -m pdu.python.pdu_conv_AccelWithCovarianceStamped <read|write> [args...]")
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
        
        py_obj = pdu_to_py_AccelWithCovarianceStamped(binary_data)
        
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
        
        py_obj = AccelWithCovarianceStamped.from_json(json_str)
        
        binary_data = py_to_pdu_AccelWithCovarianceStamped(py_obj)

        with open(output_binary_filepath, "wb") as f:
            f.write(binary_data)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
