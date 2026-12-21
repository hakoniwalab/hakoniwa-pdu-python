
import struct
from .pdu_pytype_RenderCameraFrameResponsePacket import RenderCameraFrameResponsePacket
from ..pdu_utils import *
from .. import binary_io

# dependencies for the generated Python class
from ..hako_srv_msgs.pdu_conv_ServiceResponseHeader import *
from ..hako_srv_msgs.pdu_conv_RenderCameraFrameResponse import *



def pdu_to_py_RenderCameraFrameResponsePacket(binary_data: bytearray) -> RenderCameraFrameResponsePacket:
    py_obj = RenderCameraFrameResponsePacket()
    meta_parser = binary_io.PduMetaDataParser()
    meta = meta_parser.load_pdu_meta(binary_data)
    if meta is None:
        raise ValueError("Invalid PDU binary data: MetaData not found or corrupted")
    binary_read_recursive_RenderCameraFrameResponsePacket(meta, binary_data, py_obj, binary_io.PduMetaData.PDU_META_DATA_SIZE)
    return py_obj


def binary_read_recursive_RenderCameraFrameResponsePacket(meta: binary_io.PduMetaData, binary_data: bytearray, py_obj: RenderCameraFrameResponsePacket, base_off: int):
    # array_type: single 
    # data_type: struct 
    # member_name: header 
    # type_name: ServiceResponseHeader 
    # offset: 0 size: 268 
    # array_len: 1

    tmp_py_obj = ServiceResponseHeader()
    binary_read_recursive_ServiceResponseHeader(meta, binary_data, tmp_py_obj, base_off + 0)
    py_obj.header = tmp_py_obj
    
    # array_type: single 
    # data_type: struct 
    # member_name: body 
    # type_name: RenderCameraFrameResponse 
    # offset: 272 size: 880 
    # array_len: 1

    tmp_py_obj = RenderCameraFrameResponse()
    binary_read_recursive_RenderCameraFrameResponse(meta, binary_data, tmp_py_obj, base_off + 272)
    py_obj.body = tmp_py_obj
    
    return py_obj


def py_to_pdu_RenderCameraFrameResponsePacket(py_obj: RenderCameraFrameResponsePacket) -> bytearray:
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer(binary_io.PduMetaData())
    binary_write_recursive_RenderCameraFrameResponsePacket(0, bw_container, base_allocator, py_obj)

    return build_pdu(base_allocator.to_array(), bw_container.heap_allocator.to_array(), 1152)

def binary_write_recursive_RenderCameraFrameResponsePacket(parent_off: int, bw_container: BinaryWriterContainer, allocator, py_obj: RenderCameraFrameResponsePacket):
    # array_type: single 
    # data_type: struct 
    # member_name: header 
    # type_name: ServiceResponseHeader 
    # offset: 0 size: 268 
    # array_len: 1
    type = "ServiceResponseHeader"
    off = 0

    binary_write_recursive_ServiceResponseHeader(parent_off + off, bw_container, allocator, py_obj.header)
    
    # array_type: single 
    # data_type: struct 
    # member_name: body 
    # type_name: RenderCameraFrameResponse 
    # offset: 272 size: 880 
    # array_len: 1
    type = "RenderCameraFrameResponse"
    off = 272

    binary_write_recursive_RenderCameraFrameResponse(parent_off + off, bw_container, allocator, py_obj.body)
    

if __name__ == "__main__":
    import sys
    import json

    def print_usage():
        print(f"Usage: python -m pdu.python.pdu_conv_RenderCameraFrameResponsePacket <read|write> [args...]")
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
        
        py_obj = pdu_to_py_RenderCameraFrameResponsePacket(binary_data)
        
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
        
        py_obj = RenderCameraFrameResponsePacket.from_json(json_str)
        
        binary_data = py_to_pdu_RenderCameraFrameResponsePacket(py_obj)

        with open(output_binary_filepath, "wb") as f:
            f.write(binary_data)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
