#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
车载文件传输工具
功能：选择本地文件夹，传输到指定车号的嵌入式Ubuntu系统
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import threading
import os
import json
from pathlib import Path
import tempfile
import shutil

class CarFileTransfer:
    def __init__(self, root):
        self.root = root
        self.root.title("车载文件传输工具")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # 车号IP映射
        self.car_ip_mapping = {}
        
        # 选中的文件夹路径
        self.selected_folder = tk.StringVar()
        
        # 传输状态
        self.is_transferring = False
        
        self.setup_ui()
        self.load_ip_mapping()
    
    def setup_ui(self):
        """设置用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # IP配置文件加载区域
        ttk.Label(main_frame, text="IP配置文件:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        ip_frame = ttk.Frame(main_frame)
        ip_frame.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        ip_frame.columnconfigure(0, weight=1)
        
        self.ip_file_var = tk.StringVar()
        ttk.Entry(ip_frame, textvariable=self.ip_file_var, state="readonly").grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(ip_frame, text="选择IP配置", command=self.select_ip_file).grid(row=0, column=1)
        
        # 文件夹选择区域
        ttk.Label(main_frame, text="传输文件夹:").grid(row=1, column=0, sticky=tk.W, pady=5)
        
        folder_frame = ttk.Frame(main_frame)
        folder_frame.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        folder_frame.columnconfigure(0, weight=1)
        
        ttk.Entry(folder_frame, textvariable=self.selected_folder, state="readonly").grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(folder_frame, text="选择文件夹", command=self.select_folder).grid(row=0, column=1)
        
        # 车号选择区域
        ttk.Label(main_frame, text="目标车号:").grid(row=2, column=0, sticky=tk.W, pady=5)
        
        self.car_combo = ttk.Combobox(main_frame, state="readonly", width=20)
        self.car_combo.grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # 密码输入区域
        ttk.Label(main_frame, text="SSH密码:").grid(row=3, column=0, sticky=tk.W, pady=5)
        
        password_frame = ttk.Frame(main_frame)
        password_frame.grid(row=3, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        password_frame.columnconfigure(0, weight=1)
        
        self.password_var = tk.StringVar(value="123")  # 默认密码
        password_entry = ttk.Entry(password_frame, textvariable=self.password_var, show="*", width=20)
        password_entry.grid(row=0, column=0, sticky=tk.W)
        
        # 显示/隐藏密码按钮
        self.show_password = tk.BooleanVar()
        show_pwd_btn = ttk.Checkbutton(password_frame, text="显示密码", variable=self.show_password, 
                                      command=lambda: password_entry.config(show="" if self.show_password.get() else "*"))
        show_pwd_btn.grid(row=0, column=1, padx=(10, 0))
        
        # 自动运行update.sh脚本的选项
        self.auto_run_update = tk.BooleanVar(value=True)  # 默认启用
        auto_run_frame = ttk.Frame(main_frame)
        auto_run_frame.grid(row=4, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Checkbutton(auto_run_frame, text="传输完成后自动运行 update.sh 脚本", 
                       variable=self.auto_run_update).grid(row=0, column=0, sticky=tk.W)
        
        # 传输按钮
        self.transfer_btn = ttk.Button(main_frame, text="开始传输", command=self.start_transfer)
        self.transfer_btn.grid(row=5, column=1, pady=20)
        
        # 进度条
        ttk.Label(main_frame, text="传输进度:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=6, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # 状态显示区域
        ttk.Label(main_frame, text="状态信息:").grid(row=7, column=0, sticky=(tk.W, tk.N), pady=5)
        
        # 创建文本框和滚动条
        text_frame = ttk.Frame(main_frame)
        text_frame.grid(row=7, column=1, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)
        
        self.status_text = tk.Text(text_frame, height=10, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.status_text.yview)
        self.status_text.configure(yscrollcommand=scrollbar.set)
        
        self.status_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 配置主框架的行权重
        main_frame.rowconfigure(7, weight=1)
        
        self.log_message("程序启动完成，请先选择IP配置文件")
    
    def log_message(self, message):
        """在状态文本框中添加日志信息"""
        self.status_text.insert(tk.END, f"{message}\n")
        self.status_text.see(tk.END)
        self.root.update_idletasks()
    
    def select_ip_file(self):
        """选择IP配置文件"""
        file_path = filedialog.askopenfilename(
            title="选择IP配置文件",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        if file_path:
            self.ip_file_var.set(file_path)
            self.load_ip_mapping()
    
    def load_ip_mapping(self):
        """加载车号和IP的映射关系"""
        ip_file = self.ip_file_var.get()
        if not ip_file or not os.path.exists(ip_file):
            self.log_message("请先选择有效的IP配置文件")
            return
        
        try:
            self.car_ip_mapping.clear()
            with open(ip_file, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    
                    # 支持多种格式：车号,IP 或 车号 IP 或 车号:IP
                    parts = None
                    if ',' in line:
                        parts = line.split(',', 1)
                    elif ':' in line:
                        parts = line.split(':', 1)
                    else:
                        parts = line.split(None, 1)
                    
                    if len(parts) == 2:
                        car_num = parts[0].strip()
                        ip = parts[1].strip()
                        if car_num and ip:
                            self.car_ip_mapping[car_num] = ip
                    else:
                        self.log_message(f"第{line_num}行格式错误: {line}")
            
            # 更新车号下拉框
            car_numbers = list(self.car_ip_mapping.keys())
            self.car_combo['values'] = car_numbers
            
            if car_numbers:
                self.car_combo.set(car_numbers[0])
                self.log_message(f"成功加载{len(car_numbers)}个车号的IP配置")
            else:
                self.log_message("IP配置文件中没有找到有效的车号IP映射")
                
        except Exception as e:
            self.log_message(f"加载IP配置文件失败: {str(e)}")
    
    def select_folder(self):
        """选择要传输的文件夹"""
        folder_path = filedialog.askdirectory(title="选择要传输的文件夹")
        if folder_path:
            self.selected_folder.set(folder_path)
            folder_name = os.path.basename(folder_path)
            self.log_message(f"已选择文件夹: {folder_name}")
    
    def start_transfer(self):
        """开始文件传输"""
        if self.is_transferring:
            messagebox.showwarning("警告", "正在传输中，请等待完成")
            return
        
        # 验证输入
        if not self.selected_folder.get():
            messagebox.showerror("错误", "请先选择要传输的文件夹")
            return
        
        if not self.car_combo.get():
            messagebox.showerror("错误", "请选择目标车号")
            return
        
        if not os.path.exists(self.selected_folder.get()):
            messagebox.showerror("错误", "选择的文件夹不存在")
            return
        
        # 在新线程中执行传输
        transfer_thread = threading.Thread(target=self.transfer_files)
        transfer_thread.daemon = True
        transfer_thread.start()
    
    def transfer_files(self):
        """执行文件传输（在后台线程中运行）"""
        self.is_transferring = True
        self.transfer_btn.config(state="disabled")
        self.progress.start()
        
        try:
            car_num = self.car_combo.get()
            target_ip = self.car_ip_mapping.get(car_num)
            source_folder = self.selected_folder.get()
            folder_name = os.path.basename(source_folder)
            password = self.password_var.get()
            
            self.log_message(f"开始传输到{car_num}号车 (IP: {target_ip})")
            self.log_message(f"源文件夹: {source_folder}")
            
            # 首先尝试使用sshpass（如果可用）
            sshpass_available = False
            try:
                subprocess.run(["sshpass"], capture_output=True, timeout=5)
                sshpass_available = True
                self.log_message("检测到sshpass，将使用密码认证")
            except FileNotFoundError:
                self.log_message("未检测到sshpass，尝试使用交互式认证")
            except subprocess.TimeoutExpired:
                sshpass_available = True
            
            # 检查scp命令是否可用
            try:
                subprocess.run(["scp"], capture_output=True, timeout=5)
            except FileNotFoundError:
                self.log_message("✗ 错误：系统中未找到scp命令")
                self.log_message("请安装OpenSSH客户端或Git for Windows")
                messagebox.showerror("错误", "系统中未找到scp命令\n请安装OpenSSH客户端或Git for Windows")
                return
            except subprocess.TimeoutExpired:
                pass  # scp命令存在，只是等待参数
            
            # 构建命令
            if sshpass_available and password:
                # 使用sshpass进行密码认证
                cmd = [
                    "sshpass", "-p", password,
                    "scp", 
                    "-r",  # 递归复制目录
                    "-o", "ConnectTimeout=10",  # 连接超时10秒
                    "-o", "StrictHostKeyChecking=no",  # 不检查主机密钥
                    "-o", "UserKnownHostsFile=/dev/null",  # 不保存主机密钥
                    source_folder,
                    f"gensong@{target_ip}:/home/gensong/"
                ]
                self.log_message(f"执行命令: sshpass -p *** scp -r [选项] {folder_name} gensong@{target_ip}:/home/gensong/")
            else:
                # 使用交互式认证或密钥认证
                cmd = [
                    "scp", 
                    "-r",  # 递归复制目录
                    "-o", "ConnectTimeout=10",  # 连接超时10秒
                    "-o", "StrictHostKeyChecking=no",  # 不检查主机密钥
                    "-o", "UserKnownHostsFile=/dev/null",  # 不保存主机密钥
                    source_folder,
                    f"gensong@{target_ip}:/home/gensong/"
                ]
                self.log_message(f"执行命令: scp -r [选项] {folder_name} gensong@{target_ip}:/home/gensong/")
                if not sshpass_available:
                    self.log_message("注意：可能需要手动输入密码（如果弹出命令行窗口）")
            
            # 执行命令
            if sshpass_available and password:
                # 使用sshpass，隐藏窗口
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE,
                    text=True,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
                )
            else:
                # 使用交互式认证，可能需要显示窗口让用户输入密码
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE,
                    text=True
                )
                
                # 如果没有sshpass，尝试自动输入密码
                if password:
                    try:
                        stdout, stderr = process.communicate(input=f"{password}\n", timeout=300)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        self.log_message("✗ 传输超时，已取消操作")
                        messagebox.showerror("超时", "传输超时（5分钟），操作已取消")
                        return
                else:
                    try:
                        stdout, stderr = process.communicate(timeout=300)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        self.log_message("✗ 传输超时，已取消操作")
                        messagebox.showerror("超时", "传输超时（5分钟），操作已取消")
                        return
            
            # 等待命令完成
            if sshpass_available and password:
                try:
                    stdout, stderr = process.communicate(timeout=300)  # 5分钟超时
                except subprocess.TimeoutExpired:
                    process.kill()
                    self.log_message("✗ 传输超时，已取消操作")
                    messagebox.showerror("超时", "传输超时（5分钟），操作已取消")
                    return
            
            if process.returncode == 0:
                self.log_message(f"✓ 传输成功！文件夹 '{folder_name}' 已传输到{car_num}号车")
                
                # 如果启用了自动运行update.sh脚本
                if self.auto_run_update.get():
                    self.log_message("开始执行 update.sh 脚本...")
                    script_success = self.run_update_script(target_ip, folder_name, password, sshpass_available)
                    if script_success:
                        messagebox.showinfo("成功", f"文件传输完成！\n文件夹 '{folder_name}' 已传输到{car_num}号车\nupdate.sh 脚本执行成功")
                    else:
                        messagebox.showwarning("部分成功", f"文件传输完成！\n文件夹 '{folder_name}' 已传输到{car_num}号车\n但 update.sh 脚本执行失败，请查看日志")
                else:
                    messagebox.showinfo("成功", f"文件传输完成！\n文件夹 '{folder_name}' 已传输到{car_num}号车")
            else:
                error_msg = stderr.strip() if stderr else "未知错误"
                self.log_message(f"✗ 传输失败: {error_msg}")
                
                # 提供更友好的错误信息
                if "Connection refused" in error_msg:
                    error_msg = f"连接被拒绝，请检查：\n1. IP地址是否正确\n2. SSH服务是否启动\n3. 网络连接是否正常"
                elif "No route to host" in error_msg:
                    error_msg = f"无法连接到主机，请检查网络连接和IP地址"
                elif "Permission denied" in error_msg:
                    error_msg = f"权限被拒绝，请检查用户名和密码"
                elif "Host key verification failed" in error_msg:
                    error_msg = f"主机密钥验证失败，这通常是首次连接的正常现象"
                elif "Authentication failed" in error_msg:
                    error_msg = f"认证失败，请检查密码是否正确"
                
                messagebox.showerror("传输失败", f"无法传输到{car_num}号车 (IP: {target_ip})\n\n{error_msg}")
                
        except Exception as e:
            self.log_message(f"✗ 传输异常: {str(e)}")
            messagebox.showerror("错误", f"传输过程中发生异常: {str(e)}")
        
        finally:
            self.is_transferring = False
            self.transfer_btn.config(state="normal")
            self.progress.stop()
    
    def run_update_script(self, target_ip, folder_name, password, sshpass_available):
        """在远程服务器上运行update.sh脚本"""
        try:
            # 构建远程执行命令
            # 切换到传输的文件夹目录，然后以后台方式运行update.sh脚本
            remote_cmd = f"cd /home/gensong/{folder_name} && sudo -S ./update.sh &"
            
            if sshpass_available and password:
                # 使用sshpass进行SSH连接并执行命令
                cmd = [
                    "sshpass", "-p", password,
                    "ssh",
                    "-o", "ConnectTimeout=10",
                    "-o", "StrictHostKeyChecking=no",
                    "-o", "UserKnownHostsFile=/dev/null",
                    f"gensong@{target_ip}",
                    remote_cmd
                ]
                self.log_message(f"执行命令: sshpass -p *** ssh gensong@{target_ip} 'cd /home/gensong/{folder_name} && sudo -S ./update.sh &'")
            else:
                # 使用交互式SSH连接
                cmd = [
                    "ssh",
                    "-o", "ConnectTimeout=10",
                    "-o", "StrictHostKeyChecking=no", 
                    "-o", "UserKnownHostsFile=/dev/null",
                    f"gensong@{target_ip}",
                    remote_cmd
                ]
                self.log_message(f"执行命令: ssh gensong@{target_ip} 'cd /home/gensong/{folder_name} && sudo -S ./update.sh &'")
            
            # 执行SSH命令
            if sshpass_available and password:
                # 使用sshpass，需要为sudo命令提供密码
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE,
                    text=True,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
                )
                
                # 为sudo命令提供密码（sudo密码也是123）
                try:
                    stdout, stderr = process.communicate(input=f"{password}\n", timeout=30)
                except subprocess.TimeoutExpired:
                    process.kill()
                    self.log_message("✗ update.sh脚本执行超时")
                    return False
            else:
                # 交互式执行
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE,
                    text=True
                )
                
                # 提供SSH密码和sudo密码
                if password:
                    try:
                        stdout, stderr = process.communicate(input=f"{password}\n{password}\n", timeout=30)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        self.log_message("✗ update.sh脚本执行超时")
                        return False
                else:
                    try:
                        stdout, stderr = process.communicate(timeout=30)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        self.log_message("✗ update.sh脚本执行超时")
                        return False
            
            if process.returncode == 0:
                self.log_message("✓ update.sh脚本执行成功")
                if stdout.strip():
                    self.log_message(f"脚本输出: {stdout.strip()}")
                return True
            else:
                error_msg = stderr.strip() if stderr else "未知错误"
                self.log_message(f"✗ update.sh脚本执行失败: {error_msg}")
                
                # 提供更友好的错误信息
                if "No such file or directory" in error_msg:
                    self.log_message("提示: 请确保传输的文件夹中包含update.sh文件")
                elif "Permission denied" in error_msg:
                    self.log_message("提示: 请检查update.sh文件是否有执行权限")
                elif "sudo" in error_msg and "password" in error_msg:
                    self.log_message("提示: sudo密码认证失败，请检查密码是否正确")
                
                return False
                
        except Exception as e:
            self.log_message(f"✗ 执行update.sh脚本时发生异常: {str(e)}")
            return False

def main():
    root = tk.Tk()
    app = CarFileTransfer(root)
    root.mainloop()

if __name__ == "__main__":
    main()