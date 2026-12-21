#!/usr/bin/python
# -*- coding: utf-8 -*-


from select import select


def parse_offset(filepath):
    with open(filepath) as f:
        return [line for line in f if line.strip() and not line.lstrip().startswith("//")]

def select_by_name(lines, name):
    for line in lines:
        if member_name(line) == name:
            return line
    return None

def member_name(data):
    return data.split(":")[2]

def member_type(data):
    return data.split(":")[3]

def is_primitive(data):
    return data.split(":")[1] == "primitive"

def is_single(data):
    return data.split(":")[0] == "single"

def is_array(data):
    return data.split(":")[0] == "array"

def is_varray(data):
    return data.split(":")[0] == "varray"

def array_size(data):
    if (is_single(data)):
        return 0
    if (is_varray(data)):
        return -1
    return int(data.split(":")[6])

def member_off(data):
    return int(data.split(":")[4])

def member_size(data):
    return int(data.split(":")[5])


def get_base_data_size(lines):
    """Return the end of the fixed fields, counting a varray reference as 8 bytes."""
    return max(
        (member_off(line) + (8 if is_varray(line) else member_size(line)) for line in lines),
        default=0,
    )


def get_aligned_base_data_size(lines):
    return (get_base_data_size(lines) + 7) & ~7
