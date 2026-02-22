# Podcast Transcriber

Podcast 对话转录工具，支持多说话人识别。使用 OpenAI Whisper API 进行语音转文字，自动标识说话人身份。

## 功能

- 支持 2-4 人 podcast 对话转录
- 自动识别说话人切换（Speaker 1, Speaker 2, ...）
- 使用 OpenAI Whisper API 语音转文字
- 支持 mp3, wav, m4a 音频格式
- 自动分割大文件（>25MB）
- 输出带时间戳和说话人标识的转录文本

## 安装

```bash
pip install -r requirements.txt
```

需要设置 OpenAI API Key：

```bash
export OPENAI_API_KEY="your-api-key"
```

## 使用

### 基本用法

```bash
python -m src.cli podcast.mp3
```

### 指定说话人数量

```bash
python -m src.cli podcast.mp3 -n 3
```

### 输出到文件

```bash
python -m src.cli podcast.mp3 -o transcript.txt
```

### 所有参数

```
usage: cli.py [-h] [-n {2,3,4}] [-o OUTPUT] [--api-key API_KEY]
              [--gap-threshold GAP_THRESHOLD] audio_file

参数说明：
  audio_file              音频文件路径（mp3, wav, m4a）
  -n, --num-speakers      说话人数量（默认：2）
  -o, --output            输出文件路径（默认：stdout）
  --api-key               OpenAI API Key（默认：环境变量）
  --gap-threshold         说话人切换检测间隔阈值，秒（默认：1.5）
```

## 输出示例

```
[00:00:00] Speaker 1: 大家好，欢迎收听本期节目。

[00:00:05] Speaker 2: 今天我们来聊一个很有意思的话题。

[00:00:12] Speaker 1: 没错，让我们开始吧。
```

## 测试

```bash
python -m pytest tests/ -v
```

## 项目结构

```
podcast-transcriber/
├── src/
│   ├── __init__.py
│   ├── transcriber.py    # Whisper API 转录逻辑
│   ├── diarization.py    # 说话人分离
│   └── cli.py            # 命令行接口
├── tests/
│   ├── test_transcriber.py
│   ├── test_diarization.py
│   └── test_cli.py
├── requirements.txt
└── README.md
```
