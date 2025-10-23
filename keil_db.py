#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate compile_commands.json from Keil uvprojx file
"""

import re
import json
import os
import sys
from pathlib import Path

def convert_path_to_unix(windows_path):
    """Convert Windows path with backslashes to Unix-style path"""
    return windows_path.replace('\\', '/')

def convert_relative_path(relative_path, base_dir):
    """Convert relative path to absolute path based on base directory"""
    # Replace ..\ with ../
    unix_relative = convert_path_to_unix(relative_path)
    
    # Create absolute path
    abs_path = os.path.normpath(os.path.join(base_dir, unix_relative))
    return abs_path

def extract_c_files_from_uvprojx(uvprojx_file):
    """Extract C/C++ source files from uvprojx file"""
    with open(uvprojx_file, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # Find all File entries with FileType 1 (C files)
    file_pattern = r'<File>\s*<FileName>([^<]+)</FileName>\s*<FileType>1</FileType>\s*<FilePath>([^<]+)</FilePath>'
    matches = re.findall(file_pattern, content, re.MULTILINE | re.DOTALL)
    
    c_files = []
    base_dir = os.path.dirname(uvprojx_file)
    
    for filename, filepath in matches:
        # Convert relative path to absolute
        abs_path = convert_relative_path(filepath, base_dir)
        c_files.append(abs_path)
    
    return c_files

def extract_preinclude_files(uvprojx_file):
    """Extract preinclude files from MiscControls in uvprojx file"""
    with open(uvprojx_file, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # Find MiscControls sections that contain --preinclude
    misc_pattern = r'<MiscControls>([^<]+)</MiscControls>'
    misc_matches = re.findall(misc_pattern, content)
    
    preinclude_files = []
    base_dir = os.path.dirname(uvprojx_file)
    
    for misc_control in misc_matches:
        # Look for --preinclude arguments
        preinclude_pattern = r'--preinclude\s+([^\s]+)'
        preinclude_matches = re.findall(preinclude_pattern, misc_control)
        
        for preinclude_file in preinclude_matches:
            # Convert relative path to absolute
            abs_path = convert_relative_path(preinclude_file, base_dir)
            if os.path.exists(abs_path):
                preinclude_files.append(abs_path)
            else:
                # Try to find the file in common locations
                found = False
                for search_dir in [base_dir, os.path.join(base_dir, "..", "..", "..", "src", "sample", "rws"), 
                                 os.path.join(base_dir, "..", "..", "..", "inc", "bluetooth", "leaudio")]:
                    search_path = os.path.join(search_dir, preinclude_file)
                    if os.path.exists(search_path):
                        preinclude_files.append(search_path)
                        found = True
                        break
                
                if not found:
                    print(f"Warning: Preinclude file does not exist: {abs_path}")
    
    return preinclude_files

def extract_include_paths_and_defines(uvprojx_file):
    """Extract include paths and defines from uvprojx file"""
    with open(uvprojx_file, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # Find the main IncludePath and Define sections
    include_pattern = r'<IncludePath>([^<]+)</IncludePath>'
    define_pattern = r'<Define>([^<]+)</Define>'
    
    include_matches = re.findall(include_pattern, content)
    define_matches = re.findall(define_pattern, content)
    
    # Get the longest include path (usually the main one)
    main_include_path = ""
    for path in include_matches:
        if len(path) > len(main_include_path):
            main_include_path = path
    
    # Get the defines (use the first non-empty one)
    main_defines = ""
    for defines in define_matches:
        if defines.strip():
            main_defines = defines
            break
    
    # Parse include paths
    include_paths = []
    if main_include_path:
        base_dir = os.path.dirname(uvprojx_file)
        paths = main_include_path.split(';')
        for path in paths:
            if path.strip():
                abs_path = convert_relative_path(path.strip(), base_dir)
                include_paths.append(abs_path)
    
    # Parse defines
    defines = []
    if main_defines:
        define_list = main_defines.split()
        for define in define_list:
            if define.strip():
                defines.append(define.strip())
    
    return include_paths, defines

def generate_compile_commands(uvprojx_file, output_file):
    """Generate compile_commands.json from uvprojx file"""
    
    print(f"Processing {uvprojx_file}...")
    
    # Extract C files
    c_files = extract_c_files_from_uvprojx(uvprojx_file)
    print(f"Found {len(c_files)} C source files")
    
    # Extract preinclude files
    preinclude_files = extract_preinclude_files(uvprojx_file)
    print(f"Found {len(preinclude_files)} preinclude files")
    for preinclude_file in preinclude_files:
        print(f"  - {preinclude_file}")
    
    # Extract include paths and defines
    include_paths, defines = extract_include_paths_and_defines(uvprojx_file)
    print(f"Found {len(include_paths)} include paths")
    print(f"Found {len(defines)} defines")
    
    # Generate compile commands
    compile_commands = []
    
    # Base compiler command (ARM GCC)
    base_command = [
        "arm-none-eabi-gcc",
        "-mcpu=cortex-m4",
        "-mthumb",
        "-mfpu=fpv4-sp-d16",
        "-mfloat-abi=hard",
        "-std=c99",
        "-Wall",
        "-Wextra",
        "-O2",
        "-g",
        "-c"
    ]
    
    # Add include paths
    for include_path in include_paths:
        base_command.append(f"-I{include_path}")
    
    # Add defines
    for define in defines:
        base_command.append(f"-D{define}")
    
    # Add preinclude files
    for preinclude_file in preinclude_files:
        # Convert to Unix-style path for consistency
        unix_path = convert_path_to_unix(preinclude_file)
        base_command.append(f"-include{unix_path}")
    
    # Generate entry for each C file
    for c_file in c_files:
        if os.path.exists(c_file):
            command = base_command.copy()
            command.append(c_file)
            
            compile_commands.append({
                "directory": os.getcwd(),
                "command": " ".join(command),
                "file": c_file
            })
        else:
            print(f"Warning: File does not exist: {c_file}")
    
    # Write to output file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(compile_commands, f, indent=2, ensure_ascii=False)
    
    print(f"Generated {output_file} with {len(compile_commands)} entries")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate_compile_commands.py <uvprojx_file>")
        sys.exit(1)
    uvprojx_file = sys.argv[1]
    output_file = "compile_commands.json"
    
    if not os.path.exists(uvprojx_file):
        print(f"Error: {uvprojx_file} not found")
        sys.exit(1)
    
    generate_compile_commands(uvprojx_file, output_file)
    print("Done!")
