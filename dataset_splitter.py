"""
图片数据集划分工具
支持将图片数据集按照指定比例划分为训练集和验证集
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import shutil
import random
from pathlib import Path
import traceback


class DatasetSplitter:
    """数据集划分工具主类"""

    # 支持的图片格式
    SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}

    def __init__(self, root):
        """初始化界面"""
        self.root = root
        self.root.title("图片数据集划分工具 v1.0")
        self.root.geometry("750x700")
        self.root.resizable(True, True)

        # 设置窗口图标（如果有）
        try:
            # self.root.iconbitmap('icon.ico')  # 如有图标可取消注释
            pass
        except:
            pass

        # 初始化变量
        self.image_path = tk.StringVar()
        self.label_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.train_ratio = tk.StringVar(value="80")
        self.random_split = tk.BooleanVar(value=True)
        self.include_unlabeled = tk.BooleanVar(value=False)
        self.use_same_folder = tk.BooleanVar(value=True)

        # 创建界面
        self.create_widgets()

        # 输出欢迎信息
        self.log("="*60)
        self.log("欢迎使用图片数据集划分工具")
        self.log("支持格式: jpg, jpeg, png, bmp, webp")
        self.log("="*60 + "\n")

    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # === 输入路径区域 ===
        input_group = ttk.LabelFrame(main_frame, text="输入路径设置", padding="10")
        input_group.pack(fill=tk.X, pady=5)

        # 图片路径
        ttk.Label(input_group, text="图片文件夹:").grid(row=0, column=0, sticky=tk.W, pady=3)
        ttk.Entry(input_group, textvariable=self.image_path, width=50).grid(row=0, column=1, pady=3, padx=5)
        ttk.Button(input_group, text="浏览...", command=self.browse_image_path).grid(row=0, column=2, pady=3)

        # 标签路径
        ttk.Label(input_group, text="标签文件夹:").grid(row=1, column=0, sticky=tk.W, pady=3)
        ttk.Entry(input_group, textvariable=self.label_path, width=50).grid(row=1, column=1, pady=3, padx=5)
        ttk.Button(input_group, text="浏览...", command=self.browse_label_path).grid(row=1, column=2, pady=3)

        # 同文件夹复选框
        ttk.Checkbutton(input_group, text="标签与图片在同一文件夹",
                       variable=self.use_same_folder,
                       command=self.toggle_same_folder).grid(row=2, column=0, columnspan=3, sticky=tk.W, pady=3)

        # === 输出路径区域 ===
        output_group = ttk.LabelFrame(main_frame, text="输出路径设置", padding="10")
        output_group.pack(fill=tk.X, pady=5)

        ttk.Label(output_group, text="输出文件夹:").grid(row=0, column=0, sticky=tk.W, pady=3)
        ttk.Entry(output_group, textvariable=self.output_path, width=50).grid(row=0, column=1, pady=3, padx=5)
        ttk.Button(output_group, text="浏览...", command=self.browse_output_path).grid(row=0, column=2, pady=3)

        # === 划分参数区域 ===
        param_group = ttk.LabelFrame(main_frame, text="划分参数", padding="10")
        param_group.pack(fill=tk.X, pady=5)

        # 训练集比例
        ratio_frame = ttk.Frame(param_group)
        ratio_frame.pack(fill=tk.X, pady=3)
        ttk.Label(ratio_frame, text="训练集比例:").pack(side=tk.LEFT)
        ttk.Entry(ratio_frame, textvariable=self.train_ratio, width=10).pack(side=tk.LEFT, padx=5)
        ttk.Label(ratio_frame, text="%  (验证集将自动分配剩余比例)").pack(side=tk.LEFT)

        # 随机划分
        ttk.Checkbutton(param_group, text="随机划分（取消勾选则按文件名排序）",
                       variable=self.random_split).pack(anchor=tk.W, pady=3)

        # 包含无标签图片
        ttk.Checkbutton(param_group, text="包含无标签图片（放入训练集）",
                       variable=self.include_unlabeled).pack(anchor=tk.W, pady=3)

        # === 操作按钮区域 ===
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)

        ttk.Button(button_frame, text="开始划分",
                  command=self.start_split,
                  width=20).pack(side=tk.LEFT, padx=5)

        ttk.Button(button_frame, text="清空日志",
                  command=self.clear_log,
                  width=15).pack(side=tk.LEFT, padx=5)

        ttk.Button(button_frame, text="打开输出文件夹",
                  command=self.open_output_folder,
                  width=20).pack(side=tk.LEFT, padx=5)

        # === 日志输出区域 ===
        log_group = ttk.LabelFrame(main_frame, text="运行日志", padding="5")
        log_group.pack(fill=tk.BOTH, expand=True, pady=5)

        self.log_text = scrolledtext.ScrolledText(log_group, height=15,
                                                  wrap=tk.WORD,
                                                  font=('Consolas', 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # 配置日志标签颜色
        self.log_text.tag_config('info', foreground='black')
        self.log_text.tag_config('success', foreground='green')
        self.log_text.tag_config('warning', foreground='orange')
        self.log_text.tag_config('error', foreground='red')
        self.log_text.tag_config('header', foreground='blue', font=('Consolas', 9, 'bold'))

    def browse_image_path(self):
        """浏览图片文件夹"""
        folder = filedialog.askdirectory(title="选择图片文件夹")
        if folder:
            self.image_path.set(folder)
            # 如果标签路径为空且勾选了同文件夹，自动设置
            if self.use_same_folder.get() and not self.label_path.get():
                self.label_path.set(folder)
            self.log(f"已选择图片文件夹: {folder}", 'info')

    def browse_label_path(self):
        """浏览标签文件夹"""
        folder = filedialog.askdirectory(title="选择标签文件夹")
        if folder:
            self.label_path.set(folder)
            self.log(f"已选择标签文件夹: {folder}", 'info')

    def browse_output_path(self):
        """浏览输出文件夹"""
        folder = filedialog.askdirectory(title="选择输出文件夹")
        if folder:
            self.output_path.set(folder)
            self.log(f"已选择输出文件夹: {folder}", 'info')

    def toggle_same_folder(self):
        """切换是否使用同一文件夹"""
        if self.use_same_folder.get():
            self.label_path.set(self.image_path.get())

    def log(self, message, level='info'):
        """输出日志"""
        self.log_text.insert(tk.END, message + '\n', level)
        self.log_text.see(tk.END)
        self.root.update_idletasks()

    def clear_log(self):
        """清空日志"""
        self.log_text.delete(1.0, tk.END)

    def validate_inputs(self):
        """验证输入参数"""
        errors = []
        warnings = []

        # 检查图片路径
        img_dir = self.image_path.get().strip()
        if not img_dir:
            errors.append("❌ 请选择图片文件夹")
        elif not os.path.exists(img_dir):
            errors.append(f"❌ 图片文件夹不存在: {img_dir}")
        elif not os.path.isdir(img_dir):
            errors.append(f"❌ 图片路径不是文件夹: {img_dir}")

        # 检查标签路径
        label_dir = self.label_path.get().strip()
        if not label_dir:
            errors.append("❌ 请选择标签文件夹")
        elif not os.path.exists(label_dir):
            errors.append(f"❌ 标签文件夹不存在: {label_dir}")
        elif not os.path.isdir(label_dir):
            errors.append(f"❌ 标签路径不是文件夹: {label_dir}")

        # 检查输出路径
        out_dir = self.output_path.get().strip()
        if not out_dir:
            errors.append("❌ 请选择输出文件夹")

        # 检查比例
        try:
            ratio_str = self.train_ratio.get().strip()
            if not ratio_str:
                errors.append("❌ 请输入训练集比例")
            else:
                ratio = float(ratio_str)
                if ratio <= 0 or ratio >= 100:
                    errors.append("❌ 训练集比例必须在 0 到 100 之间")
                elif ratio < 1 or ratio > 99:
                    warnings.append(f"⚠️ 训练集比例 {ratio}% 可能不合理，建议使用 70-90%")
        except ValueError:
            errors.append("❌ 训练集比例必须是有效数字")

        return errors, warnings

    def get_image_files(self, directory):
        """获取目录下所有支持的图片文件"""
        image_files = []
        try:
            for file in os.listdir(directory):
                file_path = os.path.join(directory, file)
                if os.path.isfile(file_path):
                    _, ext = os.path.splitext(file)
                    if ext.lower() in self.SUPPORTED_FORMATS:
                        image_files.append(file)
            return image_files
        except Exception as e:
            self.log(f"❌ 读取图片目录失败: {e}", 'error')
            return []

    def get_label_files(self, directory):
        """获取目录下所有标签文件（假设为.txt文件）"""
        label_files = []
        try:
            for file in os.listdir(directory):
                if file.endswith('.txt'):
                    label_files.append(file)
            return label_files
        except Exception as e:
            self.log(f"❌ 读取标签目录失败: {e}", 'error')
            return []

    def split_dataset(self):
        """执行数据集划分"""
        img_dir = self.image_path.get().strip()
        label_dir = self.label_path.get().strip()
        out_dir = self.output_path.get().strip()
        train_ratio = float(self.train_ratio.get().strip()) / 100.0

        # 创建输出目录结构
        train_img_dir = os.path.join(out_dir, 'train', 'images')
        train_label_dir = os.path.join(out_dir, 'train', 'labels')
        val_img_dir = os.path.join(out_dir, 'val', 'images')
        val_label_dir = os.path.join(out_dir, 'val', 'labels')

        for dir_path in [train_img_dir, train_label_dir, val_img_dir, val_label_dir]:
            os.makedirs(dir_path, exist_ok=True)

        self.log(f"\n📁 输出目录结构:", 'header')
        self.log(f"   {train_img_dir}")
        self.log(f"   {train_label_dir}")
        self.log(f"   {val_img_dir}")
        self.log(f"   {val_label_dir}\n")

        # 获取所有图片文件
        self.log("🔍 扫描图片文件...", 'info')
        all_images = self.get_image_files(img_dir)
        total_images = len(all_images)

        if total_images == 0:
            self.log("❌ 未找到任何支持的图片文件!", 'error')
            return False

        self.log(f"✓ 找到 {total_images} 个图片文件", 'success')

        # 获取所有标签文件
        self.log("🔍 扫描标签文件...", 'info')
        all_labels = set(self.get_label_files(label_dir))
        self.log(f"✓ 找到 {len(all_labels)} 个标签文件", 'success')

        # 分类图片：有标签的和无标签的
        labeled_images = []
        unlabeled_images = []

        self.log("\n🔍 匹配图片与标签...", 'info')
        for img in all_images:
            img_name = os.path.splitext(img)[0]
            expected_label = f"{img_name}.txt"

            if expected_label in all_labels:
                labeled_images.append((img, expected_label))
            else:
                unlabeled_images.append(img)

        num_labeled = len(labeled_images)
        num_unlabeled = len(unlabeled_images)
        num_missing_labels = num_unlabeled

        self.log(f"✓ 有标签图片: {num_labeled}", 'success')
        self.log(f"✓ 无标签图片: {num_unlabeled}", 'warning' if num_unlabeled > 0 else 'success')

        # 决定使用哪些图片
        if self.include_unlabeled.get():
            # 无标签图片全部放入训练集
            images_to_split = labeled_images
            extra_train_images = [(img, None) for img in unlabeled_images]
        else:
            # 只使用有标签的图片
            images_to_split = labeled_images
            extra_train_images = []
            if num_unlabeled > 0:
                self.log(f"⚠️ 将跳过 {num_unlabeled} 个无标签图片", 'warning')

        if not images_to_split and not extra_train_images:
            self.log("❌ 没有可用于划分的图片!", 'error')
            return False

        # 随机打乱或排序
        if self.random_split.get():
            self.log("🔀 随机打乱图片顺序...", 'info')
            random.shuffle(images_to_split)
        else:
            self.log("📋 按文件名排序...", 'info')
            images_to_split.sort(key=lambda x: x[0])

        # 划分数据集
        num_train = int(len(images_to_split) * train_ratio)
        if num_train == 0:
            num_train = 1
        if num_train == len(images_to_split):
            num_train = len(images_to_split) - 1

        train_images = images_to_split[:num_train]
        val_images = images_to_split[num_train:]

        # 加上额外的无标签图片到训练集
        if extra_train_images:
            train_images.extend(extra_train_images)

        self.log(f"\n📊 划分结果:", 'header')
        self.log(f"   总图片数: {total_images}")
        self.log(f"   成功划分: {len(train_images) + len(val_images)}")
        self.log(f"   缺失标签: {num_missing_labels}")
        self.log(f"   训练集: {len(train_images)} 张")
        self.log(f"   验证集: {len(val_images)} 张")
        self.log(f"   训练比例: {len(train_images)/(len(train_images)+len(val_images))*100:.1f}%\n")

        # 复制文件
        self.log("📁 开始复制文件...", 'info')

        # 复制训练集
        self.log(f"\n→ 复制训练集 ({len(train_images)} 张)...", 'info')
        for i, (img, label) in enumerate(train_images, 1):
            try:
                # 复制图片
                src_img = os.path.join(img_dir, img)
                dst_img = os.path.join(train_img_dir, img)
                shutil.copy2(src_img, dst_img)

                # 复制标签（如果有）
                if label:
                    src_label = os.path.join(label_dir, label)
                    dst_label = os.path.join(train_label_dir, label)
                    if os.path.exists(src_label):
                        shutil.copy2(src_label, dst_label)

                # 进度显示
                if i % 50 == 0 or i == len(train_images):
                    self.log(f"   进度: {i}/{len(train_images)}", 'info')
            except Exception as e:
                self.log(f"   ❌ 复制失败 {img}: {e}", 'error')

        # 复制验证集
        self.log(f"\n→ 复制验证集 ({len(val_images)} 张)...", 'info')
        for i, (img, label) in enumerate(val_images, 1):
            try:
                # 复制图片
                src_img = os.path.join(img_dir, img)
                dst_img = os.path.join(val_img_dir, img)
                shutil.copy2(src_img, dst_img)

                # 复制标签
                src_label = os.path.join(label_dir, label)
                dst_label = os.path.join(val_label_dir, label)
                if os.path.exists(src_label):
                    shutil.copy2(src_label, dst_label)

                # 进度显示
                if i % 50 == 0 or i == len(val_images):
                    self.log(f"   进度: {i}/{len(val_images)}", 'info')
            except Exception as e:
                self.log(f"   ❌ 复制失败 {img}: {e}", 'error')

        return True, {
            'total': total_images,
            'split': len(train_images) + len(val_images),
            'missing': num_missing_labels,
            'train': len(train_images),
            'val': len(val_images)
        }

    def start_split(self):
        """开始划分"""
        self.log("\n" + "="*60, 'header')
        self.log("开始执行数据集划分", 'header')
        self.log("="*60 + "\n")

        # 验证输入
        errors, warnings = self.validate_inputs()

        # 显示警告
        for warning in warnings:
            self.log(warning, 'warning')

        # 检查错误
        if errors:
            for error in errors:
                self.log(error, 'error')
            messagebox.showerror("输入错误", "\n".join(errors))
            return

        # 确认开始
        if not messagebox.askyesno("确认", "是否开始划分数据集？\n\n"
                                  "这将复制文件到输出目录，如果输出目录\n"
                                  "中存在同名文件将被覆盖。"):
            self.log("❌ 用户取消操作", 'warning')
            return

        try:
            # 执行划分
            result = self.split_dataset()

            if isinstance(result, tuple):
                success, stats = result
            else:
                success = result
                stats = None

            if success:
                self.log("\n" + "="*60, 'success')
                self.log("✅ 划分完成!", 'success')
                self.log("="*60, 'success')

                # 显示结果弹窗
                if stats:
                    msg = (f"数据集划分完成!\n\n"
                           f"📊 统计信息:\n"
                           f"   总图片数: {stats['total']}\n"
                           f"   成功划分: {stats['split']}\n"
                           f"   缺失标签: {stats['missing']}\n"
                           f"   训练集: {stats['train']} 张\n"
                           f"   验证集: {stats['val']} 张\n\n"
                           f"输出位置:\n{self.output_path.get()}")
                    messagebox.showinfo("完成", msg)
                else:
                    messagebox.showinfo("完成", "数据集划分完成!")
            else:
                self.log("\n❌ 划分失败!", 'error')
                messagebox.showerror("失败", "数据集划分失败，请查看日志了解详情。")

        except Exception as e:
            self.log(f"\n❌ 发生错误: {e}", 'error')
            self.log(traceback.format_exc(), 'error')
            messagebox.showerror("错误", f"发生错误:\n{str(e)}")

    def open_output_folder(self):
        """打开输出文件夹"""
        out_dir = self.output_path.get().strip()
        if out_dir and os.path.exists(out_dir):
            try:
                os.startfile(out_dir)
            except:
                self.log("❌ 无法打开文件夹", 'error')
        else:
            messagebox.showwarning("提示", "请先选择有效的输出文件夹")


def main():
    """主函数"""
    root = tk.Tk()
    app = DatasetSplitter(root)

    # 窗口居中
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')

    root.mainloop()


if __name__ == "__main__":
    main()
