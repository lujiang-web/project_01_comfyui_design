# AI Short Drama Generator

输入题材 → 自动生成竖屏短剧视频 (9:16, 1080x1920, 24fps, 6镜头)

## 快速开始

```bash
# 一键运行完整流程 (推荐)
ai-drama run "奇幻冒险"          # 创建并运行新项目
ai-drama run --latest            # 运行最近的项目
ai-drama run <project_id>        # 运行指定项目

# 或分步执行
ai-drama list                    # 列出所有项目
ai-drama status <project_id>     # 查看项目状态
ai-drama generate-script "奇幻冒险" --genre "奇幻冒险"
ai-drama create-storyboard <project_id>
ai-drama generate-audio <project_id>
ai-drama render <project_id>
ai-drama synthesize-video <project_id>
```

## 安装依赖

```bash
pip install -e .
```

**前置要求**:
- ComfyUI 运行在 `http://127.0.0.1:8188`
- FFmpeg (通过 `imageio-ffmpeg` 自动安装)

## CLI 命令

| 命令 | 说明 |
|------|------|
| `run <name>` | 一键运行 (自动创建或续命) |
| `run --latest` | 运行最近的项目 |
| `run <project_id>` | 运行指定项目 |
| `list` | 列出所有项目 (表格) |
| `status <project_id>` | 查看项目状态 |
| `create <name>` | 创建新项目 |
| `generate-script <name> --genre <genre>` | 生成剧本 |
| `create-storyboard <project_id>` | 创建分镜+Prompts |
| `generate-audio <project_id>` | 生成TTS音频+Timeline |
| `render <project_id>` | 渲染图片 |
| `synthesize-video <project_id>` | 合成最终视频 |
| `test-comfy` | 测试ComfyUI连接 |

## 支持题材

- **穿越复仇**: 女主穿越古代复仇
- **都市言情**: 现代都市爱情故事
- **奇幻冒险**: 魔法世界冒险
- **古装悬疑**: 古代案件推理

## 输出结构

```
outputs/
  <project_id>/
    script.json           # 剧本
    storyboard.json        # 分镜表
    prompts.json           # 编译后的Prompts
    characters.json        # 角色注册表
    timeline.json          # 时间轴
    audio/
      shot_001.wav        # TTS音频
      ...
    renders/
      shot_001.png        # 渲染图片
      ...
    video.mp4             # 最终视频
```

## 视频规格

| 参数 | 值 |
|------|------|
| 分辨率 | 1080x1920 |
| 帧率 | 24fps |
| 镜头数 | 6 |
| 主角数 | 1-2 |
| 时长 | 30-40秒 |
| 比例 | 9:16 竖屏 |

## 技术栈

| 组件 | 选型 |
|------|------|
| 图像生成 | ComfyUI (SDXL) |
| TTS | Edge TTS |
| 视频合成 | FFmpeg (imageio-ffmpeg) |
| CLI | Typer |
| 数据验证 | Pydantic 2.x |
| 日志 | structlog |

## 测试

```bash
# 运行所有测试
pytest tests/

# 运行鲁棒性测试
pytest tests/test_robustness.py -v
```

## 文档

- [VERSION.md](VERSION.md) - 版本历史和冻结声明
- [CHANGELOG.md](CHANGELOG.md) - 变更日志
- [BENCHMARK.md](BENCHMARK.md) - 性能基准测试
- [LIMITATIONS.md](LIMITATIONS.md) - 已知限制

## V0 冻结状态

V0.3.0 已于 2026-05-20 冻结。

**包含**: CLI, ComfyUI集成, TTS, FFmpeg合成, 角色注册表, 题材感知Prompt
**排除**: Web UI, 真实LLM脚本生成, 并行渲染, 自定义规格

详见 [VERSION.md](VERSION.md)
