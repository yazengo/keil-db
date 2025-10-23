# Keil-DB

一个用于从 Keil µVision 项目文件（`.uvprojx`）生成 `compile_commands.json` 的 Python 工具。

## 简介

`compile_commands.json` 是一个标准的编译数据库文件，被许多 C/C++ 开发工具所使用，例如：
- clangd（语言服务器）
- clang-tidy（静态分析工具）
- clang-format（代码格式化工具）
- 各种 IDE 和编辑器（VS Code, Vim, Emacs 等）

该工具可以解析 Keil 的 `.uvprojx` 项目文件，提取编译配置信息，并生成兼容的 `compile_commands.json` 文件，让你能够在现代编辑器中获得更好的代码补全、导航和分析体验。

## 功能特性

- ✅ 提取 C/C++ 源文件列表
- ✅ 解析项目包含路径（include paths）
- ✅ 提取预处理器定义（defines）
- ✅ 支持预包含文件（preinclude files）
- ✅ 自动转换 Windows 风格路径为 Unix 风格
- ✅ 支持相对路径到绝对路径的转换
- ✅ 生成 ARM Cortex-M4 的编译命令配置

## 使用方法

### 基本用法

```bash
python3 keil_db.py <path_to_uvprojx_file>
```

### 示例

```bash
python3 keil_db.py ./project/MyProject.uvprojx
```

执行后，将在当前目录下生成 `compile_commands.json` 文件。

## 输出格式

生成的 `compile_commands.json` 包含以下信息：

```json
[
  {
    "directory": "/path/to/working/directory",
    "command": "arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb ... -c /path/to/source.c",
    "file": "/path/to/source.c"
  },
  ...
]
```

## 编译器配置

默认生成的编译命令适用于 ARM Cortex-M4 架构，使用以下编译选项：

- `-mcpu=cortex-m4`：目标 CPU 为 Cortex-M4
- `-mthumb`：使用 Thumb 指令集
- `-mfpu=fpv4-sp-d16`：FPU 类型
- `-mfloat-abi=hard`：硬件浮点 ABI
- `-std=c99`：C99 标准
- `-Wall -Wextra`：启用警告
- `-O2 -g`：优化级别和调试信息

## 依赖要求

- Python 3.x
- 无需额外的第三方库（仅使用标准库）

## 注意事项

1. 该工具仅解析 Keil uvprojx 文件中 `FileType` 为 1 的文件（C 源文件）
2. 如果预包含文件不存在，工具会尝试在常见位置搜索
3. 工具会自动选择最长的包含路径配置（通常是主要的配置）
4. 生成的编译命令假定使用 ARM GCC 工具链（`arm-none-eabi-gcc`）

## 许可证

本项目采用开源许可证。

## 贡献

欢迎提交 issue 和 pull request！

