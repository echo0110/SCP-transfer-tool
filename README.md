# Car-mounted File Transfer Tool

This is a Windows desktop application designed to transfer local folders to the in-vehicle embedded Ubuntu system.

## Features



*   🚗 **Multi-vehicle Management**: Load the corresponding relationship between vehicle numbers and IP addresses via a configuration file.

*   📁 **Graphical Folder Selection**: Intuitive GUI to choose local folders for transfer.

*   🔄 **Secure File Transfer**: Uses the SCP (Secure Copy Protocol) for safe data transmission to the in-vehicle system.

*   📊 **Real-time Progress Tracking**: Displays transfer progress and status in real time.

*   ✅ **Transfer Result Notification**: Pops up prompts for successful or failed transfers.

*   🛡️ **Error Handling**: Comprehensive error capture and abnormal condition prompts.

## Usage Instructions

### 1. Prepare the IP Configuration File

Create a `.txt` file with one of the following formats (each line represents a vehicle):



*   Format 1: `Vehicle Number,IP Address` (e.g., `1,``192.168.16.1`)

*   Format 2: `Vehicle Number IP Address` (e.g., `2 ``192.168.16.2`)

*   Format 3: `Vehicle Number:IP Address` (e.g., `3:``192.168.16.3`)

### 2. Run the Program



1.  Click the **"Select IP Configuration"** button and choose your prepared IP configuration file.

2.  Click the **"Select Folder"** button and select the local folder you want to transfer.

3.  Select the target vehicle number from the drop-down menu.

4.  Click the **"Start Transfer"** button to begin the process.

### 3. Check Transfer Status



*   A progress bar will show the real-time transfer progress.

*   The status information area will display detailed transfer logs.

*   A prompt will pop up to indicate whether the transfer was successful or failed after completion.

## System Requirements



*   **Operating System**: Windows 10 / Windows 11

*   **Python Environment**: Python 3.7 or higher (required only if running the source code)

*   **Network**: Network connection to the target in-vehicle system

*   **In-vehicle System**: SSH service must be enabled

## In-vehicle System Configuration

The target in-vehicle system must meet the following requirements:



*   Running Ubuntu operating system

*   Default username: `gensong`

*   Default password: `123`

*   SSH service has been started

*   Target directory for file transfer: `/home/gensong/`

## Package as EXE File

Run the `build_exe.bat` script to automatically package the application into a standalone EXE file:



1.  Locate and run the `build_exe.bat` script.

2.  The packaged EXE file will be saved in the `dist/` directory.

## Install sshpass (Recommended)

For a better password authentication experience, it is recommended to install the `sshpass` tool:

### For Windows Users



*   Option 1: Install **Git for Windows** (which includes `sshpass` by default).

*   Option 2: Download `sshpass for Windows` from a trusted source.

### Verify Installation



1.  Open the Command Prompt (CMD) or PowerShell.

2.  Enter the command: `sshpass`

3.  If help information is displayed, the installation is successful.

## Troubleshooting

### Common Issues & Solutions



| Issue Type                    | Troubleshooting Steps                                                                                                                                                                                                                                                                                                                                                      |
| ----------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Transfer Failure              | 1. Check network connection: Use the command `ping 192.168.16.1` (replace the IP with the target vehicle’s IP) to verify connectivity.2. Confirm the in-vehicle system’s IP address is correct.3. Verify the SSH service is running: Use the command `ssh gensong@192.168.16.1` (replace the IP) to test SSH connection.4. Check if the username and password are correct. |
| Unable to Connect             | 1. Use the `ping` command to test if the target IP is reachable.2. Check the firewall settings on both the local machine and the in-vehicle system.3. Confirm that SSH port (default port 22) is open.4. Try manual SSH connection to test connectivity.                                                                                                                   |
| Permission Issues             | 1. Confirm the target directory (`/home/gensong/`) has write permissions.2. Check the permission settings of the user `gensong`.3. Verify the password is correct (default password: `123`).                                                                                                                                                                               |
| Password Authentication Issue | 1. If `sshpass` is not installed, you may need to enter the password manually.2. It is recommended to install `sshpass` for a smoother experience.3. Check if the SSH service allows password authentication (instead of only key-based authentication).                                                                                                                   |

### Pre-transfer Connection Test

Before using the tool, it is recommended to manually test the SSH connection first:



1.  Open CMD or PowerShell.

2.  Enter the command: `ssh gensong@``192.168.16.1` (replace the IP with the target vehicle’s IP).

3.  Enter the password when prompted: `123`.

4.  If you can log in successfully, the connection is normal.

## Technical Implementation



*   **GUI Framework**: Tkinter (built-in with Python)

*   **File Transfer Protocol**: SCP (Secure Copy Protocol)

*   **Multi-threading**: Used to prevent the GUI from freezing during transfer

*   **Error Handling**: Comprehensive exception capture and user-friendly prompts

## Notes



*   You may need to confirm the SSH key when connecting to the in-vehicle system for the first time.

*   Transferring large files may take a long time; please be patient.

*   Ensure the target in-vehicle system has sufficient storage space before transferring files.

*   It is recommended to back up important data in the target directory before starting the transfer.






# 车载文件传输工具

这是一个Windows桌面应用程序，用于将本地文件夹传输到车载嵌入式Ubuntu系统。

## 功能特性

- 🚗 支持多车号管理，通过配置文件加载车号和IP的对应关系
- 📁 图形化界面选择本地文件夹
- 🔄 使用SCP协议安全传输文件到车载系统
- 📊 实时显示传输进度和状态
- ✅ 传输成功/失败提示
- 🛡️ 错误处理和异常提示

## 使用方法

### 1. 准备IP配置文件
创建一个txt文件，格式如下：
```
1,192.168.16.1
2,192.168.16.2
3,192.168.16.3
```
支持的格式：
- `车号,IP地址`
- `车号 IP地址`
- `车号:IP地址`

### 2. 运行程序
1. 点击"选择IP配置"按钮，选择你的IP配置文件
2. 点击"选择文件夹"按钮，选择要传输的本地文件夹
3. 在下拉框中选择目标车号
4. 点击"开始传输"按钮

### 3. 查看传输状态
- 程序会显示传输进度条
- 状态信息区域会显示详细的传输日志
- 传输完成后会弹出成功/失败提示

## 系统要求

- Windows 10/11
- Python 3.7+ (如果运行源码)
- 网络连接到目标车载系统
- 车载系统需要开启SSH服务

## 车载系统配置

目标车载系统需要：
- Ubuntu系统
- 用户名：gensong
- 密码：123
- SSH服务已启动
- 目标目录：/home/gensong/

## 打包成exe

运行 `build_exe.bat` 脚本自动打包成独立的exe文件：

```bash
build_exe.bat
```

打包后的exe文件位于 `dist/` 目录下。

## 安装sshpass（推荐）

为了更好的密码认证体验，建议安装sshpass工具：

### Windows用户
1. 安装Git for Windows（包含sshpass）
2. 或者下载sshpass for Windows
3. 确保sshpass在系统PATH中

### 验证安装
打开命令行输入：
```bash
sshpass
```
如果显示帮助信息，说明安装成功。

## 故障排除

### 常见问题

1. **传输失败**
   - 检查网络连接：`ping 192.168.16.1`
   - 确认车载系统IP地址正确
   - 确认SSH服务已启动：`ssh gensong@192.168.16.1`
   - 检查用户名密码是否正确

2. **无法连接**
   - ping测试目标IP是否可达
   - 检查防火墙设置
   - 确认SSH端口(22)是否开放
   - 尝试手动SSH连接测试

3. **权限问题**
   - 确认目标目录(/home/gensong/)有写入权限
   - 检查用户gensong的权限设置
   - 确认密码正确（默认：123）

4. **密码认证问题**
   - 如果没有sshpass，可能需要手动输入密码
   - 建议安装sshpass以获得更好的体验
   - 检查SSH服务是否允许密码认证

### 测试连接
在使用工具前，建议先手动测试连接：
```bash
ssh gensong@192.168.16.1
# 输入密码：123
# 如果能成功登录，说明连接正常
```

## 技术实现

- **GUI框架**: tkinter (Python内置)
- **文件传输**: SCP (Secure Copy Protocol)
- **多线程**: 避免界面冻结
- **错误处理**: 完整的异常捕获和用户提示

## 注意事项

- 首次连接可能需要确认SSH密钥
- 大文件传输可能需要较长时间
- 确保目标系统有足够的存储空间
- 建议在传输前备份重要数据