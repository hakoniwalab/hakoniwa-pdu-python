
import struct
from .pdu_pytype_RenderCameraFrameRequestPacket import RenderCameraFrameRequestPacket
from ..pdu_utils import *
from .. import binary_io

# dependencies for the generated Python class
from ..hako_srv_msgs.pdu_conv_ServiceRequestHeader import *
from ..hako_srv_msgs.pdu_conv_RenderCameraFrameRequest import *



def pdu_to_py_RenderCameraFrameRequestPacket(binary_data: bytearray) -> RenderCameraFrameRequestPacket:
    py_obj = RenderCameraFrameRequestPacket()
    meta_parser = binary_io.PduMetaDataParser()
    meta = meta_parser.load_pdu_meta(binary_data)
    if meta is None:
        raise ValueError("Invalid PDU binary data: MetaData not found or corrupted")
    binary_read_recursive_RenderCameraFrameRequestPacket(meta, binary_data, py_obj, binary_io.PduMetaData.PDU_META_DATA_SIZE)
    return py_obj


def binary_read_recursive_RenderCameraFrameRequestPacket(meta: binary_io.PduMetaData, binary_data: bytearray, py_obj: RenderCameraFrameRequestPacket, base_off: int):
    # array_type: single 
    # data_type: struct 
    # member_name: header 
    # type_name: ServiceRequestHeader 
    # offset: 0 size: 268 
    # array_len: 1

    tmp_py_obj = ServiceRequestHeader()
    binary_read_recursive_ServiceRequestHeader(meta, binary_data, tmp_py_obj, base_off + 0)
    py_obj.header = tmp_py_obj
    
    # array_type: single 
    # data_type: struct 
    # member_name: body 
    # type_name: RenderCameraFrameRequest 
    # offset: 272 size: 208 
    # array_len: 1

    tmp_py_obj = RenderCameraFrameRequest()
    binary_read_recursive_RenderCameraFrameRequest(meta, binary_data, tmp_py_obj, base_off + 272)
    py_obj.body = tmp_py_obj
    
    return py_obj


def py_to_pdu_RenderCameraFrameRequestPacket(py_obj: RenderCameraFrameRequestPacket) -> bytearray:
    base_allocator = DynamicAllocator(False)
    bw_container = BinaryWriterContainer(binary_io.PduMetaData())
    binary_write_recursive_RenderCameraFrameRequestPacket(0, bw_container, base_allocator, py_obj)

    return build_pdu(base_allocator.to_array(), bw_container.heap_allocator.to_array(), 480)

def binary_write_recursive_RenderCameraFrameRequestPacket(parent_off: int, bw_container: BinaryWriterContainer, allocator, py_obj: RenderCameraFrameRequestPacket):
    # array_type: single 
    # data_type: struct 
    # member_name: header 
    # type_name: ServiceRequestHeader 
    # offset: 0 size: 268 
    # array_len: 1
    type = "ServiceRequestHeader"
    off = 0

    binary_write_recursive_ServiceRequestHeader(parent_off + off, bw_container, allocator, py_obj.header)
    
    # array_type: single 
    # data_type: struct 
    # member_name: body 
    # type_name: RenderCameraFrameRequest 
    # offset: 272 size: 208 
    # array_len: 1
    type = "RenderCameraFrameRequest"
    off = 272

    binary_write_recursive_RenderCameraFrameRequest(parent_off + off, bw_container, allocator, py_obj.body)
    

if __name__ == "__main__":
    import sys
    import json

    def print_usage():
        print(f"Usage: python -m pdu.python.pdu_conv_RenderCameraFrameRequestPacket <read|write> [args...]")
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
        
        py_obj = pdu_to_py_RenderCameraFrameRequestPacket(binary_data)
        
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
        
        py_obj = RenderCameraFrameRequestPacket.from_json(json_str)
        
        binary_data = py_to_pdu_RenderCameraFrameRequestPacket(py_obj)

        with open(output_binary_filepath, "wb") as f:
            f.write(binary_data)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
