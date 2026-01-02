# -*- coding: utf-8 -*-
import os
from pydub import AudioSegment

# ===================== 【可自定义修改的参数】 =====================
SOURCE_FOLDER = "./"  # 你的MP3文件存放目录（相对路径/绝对路径都可以）
OUTPUT_FOLDER = "./mp3_loud_files"  # 处理后的文件保存目录，自动创建
GAIN_DB = 8  # 音量增大的分贝值 ✅ 推荐范围：2~10 分贝，超过10可能破音失真
# ================================================================

# 创建输出文件夹
if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

# 获取文件夹内所有文件
file_list = os.listdir(SOURCE_FOLDER)
success_count = 0

print(f"开始批量处理，共检测到 {len(file_list)} 个文件，正在过滤MP3文件...\n")

for file_name in file_list:
    # 只处理 mp3 文件（忽略大小写，兼容 .MP3）
    if file_name.lower().endswith(".mp3"):
        file_path = os.path.join(SOURCE_FOLDER, file_name)
        try:
            # 读取MP3音频文件
            audio = AudioSegment.from_mp3(file_path)
            # 核心操作：增大音量 ✅
            audio_loud = audio + GAIN_DB
            # 保存处理后的文件到输出目录
            output_path = os.path.join(OUTPUT_FOLDER, file_name)
            audio_loud.export(output_path, format="mp3", bitrate="320k")  # 320k保证音质不降低
            
            print(f"✅ 处理成功：{file_name}")
            success_count += 1
        except Exception as e:
            print(f"❌ 处理失败【跳过】：{file_name}，错误原因：{str(e)}")
    else:
        print(f"ℹ️  跳过非MP3文件：{file_name}")

print(f"\n===== 处理完成！=====")
print(f"成功处理 {success_count} 个MP3文件，处理后的文件在：{OUTPUT_FOLDER}")