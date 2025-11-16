#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windsurf 机器码修改工具 (macOS 版)
自动修改 Windsurf 配置文件中的机器标识信息
"""

import os
import json
import uuid
import random
import string
import stat
from pathlib import Path
import sys
import subprocess
import time

class WindsurfMachineIdModifier:
    """Windsurf 机器码修改器"""

    def __init__(self):
        self.user_home = os.path.expanduser("~")
        self.storage_file_path = None

    def check_environment(self):
        """检查运行环境"""
        print("🔍 检查运行环境...")

        # 检查操作系统 (macOS 在 Python 中通常识别为 darwin)
        if sys.platform != 'darwin':
            print("❌ 错误：此程序仅支持 macOS 系统")
            return False

        print(f"✅ 用户主目录: {self.user_home}")

        # 构建目标文件路径 (macOS 标准路径)
        # ~/Library/Application Support/Windsurf/User/globalStorage/storage.json
        self.storage_file_path = Path(self.user_home) / "Library" / "Application Support" / "Windsurf" / "User" / "globalStorage" / "storage.json"

        print(f"🎯 目标文件: {self.storage_file_path}")

        # 检查文件是否存在
        if not self.storage_file_path.exists():
            print(f"❌ 错误：目标文件不存在: {self.storage_file_path}")
            print("   请确认 Windsurf 是否已安装并至少运行过一次。")
            return False

        print("✅ 目标文件存在")
        return True

    def detect_windsurf_processes(self):
        """检测 Windsurf 相关进程"""
        print("🔍 扫描 Windsurf 相关进程...")
        windsurf_processes = []
        # macOS 下进程名通常是 Windsurf
        process_names = ['Windsurf', 'Electron'] 

        for process_name in process_names:
            try:
                # 使用 pgrep 查找进程
                result = subprocess.run(
                    ['pgrep', '-i', process_name], # -i 忽略大小写
                    capture_output=True, text=True
                )
                if result.returncode == 0 and result.stdout.strip():
                    windsurf_processes.append(process_name)
                    print(f"  🔍 发现进程: {process_name} (PID: {result.stdout.strip().replace(chr(10), ', ')})")
            except subprocess.CalledProcessError:
                continue
            except FileNotFoundError:
                # 如果系统没有 pgrep 命令
                pass

        return windsurf_processes

    def kill_windsurf_processes(self, process_list):
        """终止 Windsurf 进程"""
        print("🔄 正在关闭 Windsurf 进程...")
        success = True

        for process_name in process_list:
            try:
                # 使用 pkill 终止进程
                subprocess.run(
                    ['pkill', '-i', process_name],
                    capture_output=True, check=False
                )
                print(f"  ✅ 已尝试终止进程: {process_name}")
            except Exception as e:
                print(f"  ❌ 终止进程失败 {process_name}: {e}")
                success = False

        #再次检查是否真的关闭了
        time.sleep(1)
        remaining = self.detect_windsurf_processes()
        if remaining:
            print(f"⚠️  警告：仍有进程未关闭: {remaining}")
            return False
        return True

    def check_and_close_windsurf(self):
        """检查并关闭 Windsurf 进程"""
        processes = self.detect_windsurf_processes()

        if not processes:
            print("✅ 未发现 Windsurf 进程")
            return True

        print(f"⚠️  发现运行中的 Windsurf 进程: {', '.join(processes)}")
        
        # 询问用户是否关闭
        print("正在尝试自动关闭...")

        if self.kill_windsurf_processes(processes):
            print("✅ 所有 Windsurf 进程已关闭")
            print("⏳ 等待文件锁释放...")
            time.sleep(2)  # 等待文件锁释放
            return True
        else:
            print("❌ 无法完全关闭进程，请手动退出 Windsurf 后重试")
            return False

    def generate_machine_id(self):
        """生成32位十六进制机器ID"""
        return ''.join(random.choices(string.hexdigits.lower(), k=32))

    def generate_sqm_id(self):
        """生成标准UUID格式的SQM ID（带大括号）"""
        return "{" + str(uuid.uuid4()).upper() + "}"

    def generate_dev_device_id(self):
        """生成32位十六进制设备ID"""
        return ''.join(random.choices(string.hexdigits.lower(), k=32))

    def read_storage_file(self):
        """读取storage.json文件"""
        print("📖 读取配置文件...")
        try:
            with open(self.storage_file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            print("✅ 配置文件读取成功")
            return data
        except json.JSONDecodeError as e:
            print(f"❌ JSON格式错误: {e}")
            return None
        except Exception as e:
            print(f"❌ 读取文件失败: {e}")
            return None

    def modify_machine_ids(self, data):
        """修改机器标识信息"""
        print("🔧 生成新的机器标识...")

        # 生成新的随机值
        new_machine_id = self.generate_machine_id()
        new_sqm_id = self.generate_sqm_id()
        new_dev_device_id = self.generate_dev_device_id()

        # 显示原始值（如果存在）
        print("\n📋 原始值:")
        print(f"  telemetry.machineId: {data.get('telemetry.machineId', '未设置')}")
        print(f"  telemetry.sqmId: {data.get('telemetry.sqmId', '未设置')}")
        print(f"  telemetry.devDeviceId: {data.get('telemetry.devDeviceId', '未设置')}")

        # 修改值
        data['telemetry.machineId'] = new_machine_id
        data['telemetry.sqmId'] = new_sqm_id
        data['telemetry.devDeviceId'] = new_dev_device_id

        # 显示新值
        print("\n🆕 新值:")
        print(f"  telemetry.machineId: {new_machine_id}")
        print(f"  telemetry.sqmId: {new_sqm_id}")
        print(f"  telemetry.devDeviceId: {new_dev_device_id}")

        return data

    def backup_file(self):
        """备份原始文件"""
        backup_path = self.storage_file_path.with_suffix('.json.backup')
        print(f"📦 创建备份: {backup_path}")
        try:
            import shutil
            shutil.copy2(self.storage_file_path, backup_path)
            print("✅ 备份成功")
            return True
        except Exception as e:
            print(f"⚠️ 备份失败: {e}")
            return False

    def write_storage_file(self, data):
        """写入修改后的数据到文件"""
        print("\n💾 保存修改后的配置...")
        try:
            # 先移除只读属性（如果有），macOS 使用 chmod
            if self.storage_file_path.exists():
                # S_IWRITE | S_IREAD 相当于 chmod 600 或 644 (取决于umask)
                os.chmod(self.storage_file_path, stat.S_IWRITE | stat.S_IREAD)

            with open(self.storage_file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print("✅ 配置文件保存成功")
            return True
        except Exception as e:
            print(f"❌ 保存文件失败: {e}")
            return False

    def set_readonly(self):
        """设置文件为只读"""
        print("🔒 设置文件为只读...")
        try:
            # macOS 设置只读 (User Read Only)
            os.chmod(self.storage_file_path, stat.S_IREAD)
            print("✅ 文件已设置为只读")
            return True
        except Exception as e:
            print(f"❌ 设置只读失败: {e}")
            return False

    def run(self):
        """运行主程序"""
        print("🚀 Windsurf 机器码修改工具 (macOS)")
        print("=" * 50)

        # 检查环境
        if not self.check_environment():
            return False

        # 检查并关闭 Windsurf 进程
        if not self.check_and_close_windsurf():
            return False
            
        # 备份文件
        self.backup_file()

        # 读取配置文件
        data = self.read_storage_file()
        if data is None:
            return False

        # 修改机器标识
        modified_data = self.modify_machine_ids(data)

        # 保存修改
        if not self.write_storage_file(modified_data):
            return False

        # 设置只读
        if not self.set_readonly():
            return False

        print("\n" + "=" * 50)
        print("🎉 机器码修改完成！")
        print("⚠️  注意：文件已设置为只读，如需再次修改请先取消只读属性")
        # macOS 上取消只读命令提示
        print(f"💡 提示：若要手动恢复权限，可运行: chmod +w \"{self.storage_file_path}\"")

        return True

def main():
    """主函数"""
    try:
        modifier = WindsurfMachineIdModifier()
        success = modifier.run()

        if success:
            print("\n修改成功，程序退出。")
            sys.exit(0)
        else:
            print("\n程序执行失败。")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\n用户中断程序执行")
        sys.exit(1)
    except Exception as e:
        print(f"\n程序执行出错: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
