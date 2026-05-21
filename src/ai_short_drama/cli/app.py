"""命令行界面"""
import json
from pathlib import Path
from typing import Optional

import typer

from ..config import get_config, load_config
from ..output.project_store import get_project_store
from ..utils.logging import setup_logging, get_logger
from ..models.project import Project, ProjectStatus

app = typer.Typer(help="AI短剧生成工具", no_args_is_help=True)
logger = get_logger(__name__)


# 题材关键词映射
GENRE_KEYWORDS = {
    "穿越": "穿越复仇",
    "复仇": "穿越复仇",
    "都市": "都市言情",
    "言情": "都市言情",
    "爱情": "都市言情",
    "奇幻": "奇幻冒险",
    "冒险": "奇幻冒险",
    "魔法": "奇幻冒险",
    "古装": "古装悬疑",
    "悬疑": "古装悬疑",
    "推理": "古装悬疑",
    "探案": "古装悬疑",
}


def _guess_genre_from_name(name: str) -> str:
    """从项目名称猜测题材"""
    for keyword, genre in GENRE_KEYWORDS.items():
        if keyword in name:
            return genre
    return "穿越复仇"  # 默认


@app.command()
def create(
    name: str = typer.Argument(..., help="项目名称/题材"),
    genre: str = typer.Option("unknown", "--genre", "-g", help="题材类型"),
    output_dir: Path = typer.Option(None, "--output", "-o", help="输出目录"),
):
    """创建新项目"""
    setup_logging()

    config = get_config()
    output_path = Path(output_dir) if output_dir else Path(config.output_dir)

    store = get_project_store()

    project = store.create_project(name=name, genre=genre)
    logger.info("project_created", project_id=project.id, name=name, genre=genre)

    typer.echo(f"[OK] 项目创建成功")
    typer.echo(f"  名称: {project.name}")
    typer.echo(f"  题材: {project.genre}")
    typer.echo(f"  ID: {project.id}")
    typer.echo(f"  输出: {project.output_dir}")

    return project


@app.command("list")
def list_projects():
    """列出所有项目 (简明表格)"""
    setup_logging()

    store = get_project_store()
    projects = store.list_projects()

    if not projects:
        typer.echo("暂无项目")
        return

    # Table header
    typer.echo(f"{'PROJECT_ID':<38} {'TITLE':<20} {'STATUS':<12} {'CREATED'}")
    typer.echo("-" * 90)

    for p in projects:
        created = str(p.created_at)[:19] if p.created_at else ""
        typer.echo(f"{p.id:<38} {p.name:<20} {p.status.value:<12} {created}")


@app.command()
def status(
    project_id: str = typer.Argument(..., help="项目ID或名称"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="显示详细信息"),
):
    """查看项目状态"""
    setup_logging()

    store = get_project_store()
    project = store.load_project(project_id)

    if not project:
        typer.echo(f"[FAIL] 项目未找到: {project_id}", err=True)
        raise typer.Exit(1)

    typer.echo(f"项目: {project.name}")
    typer.echo(f"ID: {project.id}")
    typer.echo(f"状态: {project.status.value}")
    typer.echo(f"创建: {project.created_at}")
    typer.echo(f"")

    # 检查各阶段产物
    has_script = project.script_path and Path(project.script_path).exists()
    has_storyboard = project.storyboard_path and Path(project.storyboard_path).exists()
    has_prompts = project.prompts_path and Path(project.prompts_path).exists()
    has_timeline = project.timeline_path and Path(project.timeline_path).exists()
    has_video = project.video_path and Path(project.video_path).exists()

    typer.echo("  阶段:")
    typer.echo(f"    剧本:     {'[OK]' if has_script else '[--]'}")
    typer.echo(f"    分镜:     {'[OK]' if has_storyboard else '[--]'}")
    typer.echo(f"    Prompts: {'[OK]' if has_prompts else '[--]'}")
    typer.echo(f"    音频:     {'[OK]' if has_timeline else '[--]'}")
    typer.echo(f"    视频:     {'[OK]' if has_video else '[--]'}")

    if verbose and has_video:
        size_mb = Path(project.video_path).stat().st_size / 1024 / 1024
        typer.echo(f"\n  视频信息:")
        typer.echo(f"    大小: {size_mb:.1f} MB")
        typer.echo(f"    路径: {project.video_path}")

    if verbose and has_timeline:
        with open(project.timeline_path, "r", encoding="utf-8") as f:
            tl = json.load(f)
        typer.echo(f"\n  时间轴:")
        typer.echo(f"    总时长: {tl.get('total_duration', 0):.1f}s")
        typer.echo(f"    镜头数: {len(tl.get('items', []))}")
        typer.echo(f"    分辨率: {tl.get('resolution', ['?'])[0]}x{tl.get('resolution', ['?'])[1]}")
        typer.echo(f"    帧率: {tl.get('fps', 0)} fps")


@app.command()
def delete(
    project_id: str = typer.Argument(..., help="项目ID或名称"),
    force: bool = typer.Option(False, "--force", "-f", help="强制删除"),
):
    """删除项目"""
    setup_logging()

    store = get_project_store()
    project = store.load_project(project_id)

    if not project:
        typer.echo(f"[FAIL] 项目未找到: {project_id}", err=True)
        raise typer.Exit(1)

    if not force:
        confirm = typer.confirm(f"确定要删除项目 {project.name} 吗?")
        if not confirm:
            raise typer.Exit(0)

    # 删除项目目录
    import shutil
    project_dir = project.output_dir
    if project_dir.exists():
        shutil.rmtree(project_dir)

    typer.echo(f"项目已删除: {project.name}")


@app.command()
def test_comfy():
    """测试 ComfyUI API 连通性"""
    setup_logging()

    from ..integration.comfyui_client import ComfyUIClient

    with ComfyUIClient() as client:
        if client.test_connection():
            typer.echo("[OK] ComfyUI API 连接成功!")
        else:
            typer.echo("[FAIL] ComfyUI API 连接失败!", err=True)
            raise typer.Exit(1)


@app.command()
def test_render(
    prompt: str = typer.Option(..., "--prompt", "-p", help="测试用的 prompt"),
    output: Path = typer.Option("./cache/renders", "--output", "-o", help="输出目录"),
):
    """测试 ComfyUI 渲染一张图"""
    import time

    setup_logging()

    from ..renderer.comfy_renderer import ComfyRenderer, create_test_prompt

    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 创建测试 prompt
    test_prompt = create_test_prompt(prompt)

    typer.echo(f"分辨率: 1024x1536 (竖屏)")
    typer.echo(f"Steps: 28, CFG: 7.0, Sampler: dpmpp_2m karras")
    typer.echo(f"Prompt: {prompt}")
    typer.echo("正在渲染...")

    # 执行渲染并计时
    start_time = time.time()

    with ComfyRenderer() as renderer:
        images = renderer.render(
            prompt=test_prompt,
            output_dir=output_dir,
            width=1024,
            height=1536,
        )

    elapsed = time.time() - start_time

    if images:
        typer.echo(f"[OK] 渲染成功!")
        typer.echo(f"  图片: {images[0]}")
        typer.echo(f"  耗时: {elapsed:.1f}秒")
    else:
        typer.echo("[FAIL] 渲染失败!", err=True)
        raise typer.Exit(1)


@app.command()
def generate_script(
    name: str = typer.Argument(..., help="剧本名称/题材"),
    genre: str = typer.Option("穿越复仇", "--genre", "-g", help="题材类型"),
):
    """生成短剧剧本并保存到项目"""
    import time

    setup_logging()

    from ..core.script_generator import ScriptGenerator
    from ..output.project_store import get_project_store

    typer.echo(f"生成剧本: {name}")
    typer.echo(f"题材: {genre}")

    # 创建项目
    store = get_project_store()
    project = store.create_project(name=name, genre=genre)

    typer.echo("正在生成...")

    start_time = time.time()

    # 生成剧本
    generator = ScriptGenerator()
    script = generator.generate(
        genre=genre,
        name=name,
        target_shots=6,
        target_duration=30,
    )

    # 保存剧本
    store.save_script(project, script)

    elapsed = time.time() - start_time

    typer.echo(f"[OK] 剧本生成成功!")
    typer.echo(f"  项目ID: {project.id}")
    typer.echo(f"  标题: {script.title}")
    typer.echo(f"  一句话: {script.logline}")
    typer.echo(f"  镜头数: {script.target_shots}")
    typer.echo(f"  预估时长: {script.duration_estimate}秒")
    typer.echo(f"  耗时: {elapsed:.1f}秒")

    # 统计对话
    dialogue_count = 0
    for act in script.acts:
        for scene in act.scenes:
            dialogue_count += len(scene.dialogues)

    typer.echo(f"  对话数: {dialogue_count}")
    typer.echo(f"  保存位置: {project.script_path}")

    return project, script


@app.command()
def create_storyboard(
    project_id: str = typer.Argument(..., help="项目ID"),
):
    """从剧本创建分镜表"""
    import time

    setup_logging()

    from ..core.storyboard_manager import create_storyboard_manager
    from ..prompt_compiler import create_compiler
    from ..output.project_store import get_project_store

    store = get_project_store()
    project = store.load_project(project_id)

    if not project:
        typer.echo(f"项目未找到: {project_id}", err=True)
        raise typer.Exit(1)

    # 加载剧本
    script = store.load_script(project)
    if not script:
        typer.echo(f"项目没有剧本: {project_id}", err=True)
        raise typer.Exit(1)

    typer.echo(f"剧本: {script.title}")
    typer.echo("正在创建分镜...")

    start_time = time.time()

    # 创建分镜
    storyboard_mgr = create_storyboard_manager()
    storyboard = storyboard_mgr.create_storyboard(script)
    storyboard.project_id = project.id

    # 保存分镜
    store.save_storyboard(project, storyboard)

    # 编译 prompts - 设置项目上下文
    compiler = create_compiler(style="cinematic")
    compiler.set_project(project.id, project.output_dir, project.genre)
    prompts = compiler.compile_batch(storyboard.shots)

    # 保存 prompts
    store.save_prompts(project, prompts)

    elapsed = time.time() - start_time

    typer.echo(f"[OK] 分镜创建成功!")
    typer.echo(f"  镜头数: {storyboard.shot_count}")
    typer.echo(f"  预估时长: {storyboard.total_duration}秒")
    typer.echo(f"  耗时: {elapsed:.1f}秒")
    typer.echo(f"  分镜保存: {project.storyboard_path}")
    typer.echo(f"  Prompts保存: {project.prompts_path}")

    # 显示前3个镜头的 prompt
    typer.echo("\n前3个镜头 Prompt 预览:")
    for i, prompt in enumerate(prompts[:3]):
        typer.echo(f"\n  镜头 {i+1} ({prompt.shot_id}):")
        typer.echo(f"    {prompt.main_prompt[:80]}...")

    return storyboard, prompts


@app.command()
def generate_audio(
    project_id: str = typer.Argument(..., help="项目ID"),
):
    """生成 TTS 音频和 Timeline"""
    import asyncio

    setup_logging()

    from ..output.project_store import get_project_store
    from ..audio.tts_generator import generate_tts_for_shot

    store = get_project_store()
    project = store.load_project(project_id)

    if not project:
        typer.echo(f"项目未找到: {project_id}", err=True)
        raise typer.Exit(1)

    # 加载分镜
    storyboard = store.load_storyboard(project)
    if not storyboard:
        typer.echo(f"项目没有分镜: {project_id}", err=True)
        raise typer.Exit(1)

    typer.echo(f"项目: {project.name}")
    typer.echo(f"镜头数: {storyboard.shot_count}")

    # 创建音频目录
    audio_dir = store.get_audio_dir(project)
    audio_dir.mkdir(parents=True, exist_ok=True)

    typer.echo("正在生成 TTS 音频...")

    # 生成每个镜头的 TTS
    async def _generate_all():
        tasks = []
        for shot in storyboard.shots:
            text = shot.dialogue or shot.narration or ""
            tasks.append(generate_tts_for_shot(shot.id, text, audio_dir))

        results = await asyncio.gather(*tasks, return_exceptions=True)

        for shot, result in zip(storyboard.shots, results):
            if isinstance(result, Exception):
                typer.echo(f"  {shot.id}: 失败 - {result}")
            else:
                path, duration = result
                typer.echo(f"  {shot.id}: OK ({duration:.1f}s)")

        return results

    asyncio.run(_generate_all())

    # 构建时间轴
    typer.echo("正在构建时间轴...")

    from ..pipeline.timeline_builder import build_timeline

    timeline = build_timeline(
        project_id=project.id,
        shots=storyboard.shots,
        audio_dir=audio_dir,
        render_dir=None,  # 还没渲染
    )

    # 保存时间轴
    store.save_timeline(project, timeline)

    typer.echo(f"[OK] TTS + Timeline 完成!")
    typer.echo(f"  音频目录: {audio_dir}")
    typer.echo(f"  时间轴: {project.timeline_path}")
    typer.echo(f"  总时长: {timeline.total_duration}秒")

    return timeline


@app.command()
def render(
    project_id: str = typer.Argument(..., help="项目ID"),
    force: bool = typer.Option(False, "--force", "-f", help="强制重新渲染已存在的图片"),
):
    """渲染所有镜头图片"""
    import time

    setup_logging()

    from ..output.project_store import get_project_store
    from ..renderer.comfy_renderer import ComfyRenderer
    from ..models.prompt import CompiledPrompt, PromptMetadata
    import json

    store = get_project_store()
    project = store.load_project(project_id)

    if not project:
        typer.echo(f"项目未找到: {project_id}", err=True)
        raise typer.Exit(1)

    # 加载 prompts
    if not project.prompts_path or not Path(project.prompts_path).exists():
        typer.echo(f"项目没有 Prompts: {project_id}", err=True)
        raise typer.Exit(1)

    with open(project.prompts_path, "r", encoding="utf-8") as f:
        prompts_data = json.load(f)

    typer.echo(f"项目: {project.name}")
    typer.echo(f"镜头数: {len(prompts_data)}")

    # 创建渲染目录
    renders_dir = store.get_renders_dir(project)
    renders_dir.mkdir(parents=True, exist_ok=True)

    typer.echo("正在渲染图片...")

    start_time = time.time()
    rendered_count = 0
    skipped_count = 0

    with ComfyRenderer() as renderer:
        for i, prompt_data in enumerate(prompts_data):
            shot_id = prompt_data["shot_id"]

            # 检查是否已渲染
            existing_files = list(renders_dir.glob(f"{shot_id}*"))
            if existing_files and not force:
                typer.echo(f"  {shot_id}: 已存在，跳过 (use -f to re-render)")
                skipped_count += 1
                continue

            typer.echo(f"  {shot_id}: 渲染中...")

            # 构建 CompiledPrompt
            metadata = PromptMetadata(**prompt_data.get("metadata", {}))
            prompt = CompiledPrompt(
                shot_id=shot_id,
                main_prompt=prompt_data["main_prompt"],
                negative_prompt=prompt_data["negative_prompt"],
                metadata=metadata,
            )

            try:
                images = renderer.render(prompt, renders_dir)
                if images:
                    typer.echo(f"  {shot_id}: OK ({images[0].name})")
                    rendered_count += 1
                else:
                    typer.echo(f"  {shot_id}: 失败")
            except Exception as e:
                typer.echo(f"  {shot_id}: 错误 - {e}")

    elapsed = time.time() - start_time

    typer.echo(f"\n[OK] 渲染完成!")
    typer.echo(f"  成功: {rendered_count}")
    typer.echo(f"  跳过: {skipped_count}")
    typer.echo(f"  耗时: {elapsed:.1f}秒")
    typer.echo(f"  输出目录: {renders_dir}")

    # 更新 timeline 中的 image_path
    typer.echo("更新 timeline...")

    timeline_path = project.timeline_path
    if timeline_path and timeline_path.exists():
        with open(timeline_path, "r", encoding="utf-8") as f:
            timeline_data = json.load(f)

        for item in timeline_data.get("items", []):
            shot_id = item["shot_id"]
            # 查找对应的渲染图片
            possible_paths = [
                renders_dir / f"{shot_id}.png",
                renders_dir / f"{shot_id}.jpg",
                renders_dir / f"{shot_id}_0001.png",
            ]
            for p in possible_paths:
                if p.exists():
                    item["image_path"] = str(p)
                    break

        with open(timeline_path, "w", encoding="utf-8") as f:
            json.dump(timeline_data, f, indent=2, ensure_ascii=False)

        typer.echo(f"  timeline 已更新: {timeline_path}")

    return rendered_count, skipped_count


@app.command()
def synthesize_video(
    project_id: str = typer.Argument(..., help="项目ID"),
    output_name: str = typer.Option(None, "--output", "-o", help="输出文件名"),
):
    """合成最终视频 (图片 + 音频 + 字幕)"""
    import time

    setup_logging()

    from ..output.project_store import get_project_store
    from ..integration.ffmpeg_builder import FFmpegBuilder

    store = get_project_store()
    project = store.load_project(project_id)

    if not project:
        typer.echo(f"项目未找到: {project_id}", err=True)
        raise typer.Exit(1)

    # 加载 timeline
    timeline_path = project.timeline_path
    if not timeline_path or not Path(timeline_path).exists():
        typer.echo(f"项目没有 Timeline: {project_id}", err=True)
        raise typer.Exit(1)

    with open(timeline_path, "r", encoding="utf-8") as f:
        timeline_data = json.load(f)

    typer.echo(f"项目: {project.name}")
    typer.echo(f"镜头数: {len(timeline_data['items'])}")
    typer.echo(f"总时长: {timeline_data['total_duration']}秒")

    # 生成输出文件名
    if not output_name:
        output_name = f"{project.name}_{project.id[:8]}.mp4"

    output_path = project.output_dir / output_name

    typer.echo(f"\n输出: {output_path}")
    typer.echo("正在合成视频...")

    start_time = time.time()

    # 执行合成
    builder = FFmpegBuilder()
    success = builder.build(
        timeline_data=timeline_data,
        renders_dir=store.get_renders_dir(project),
        audio_dir=store.get_audio_dir(project),
        output_path=output_path,
    )

    elapsed = time.time() - start_time

    if success:
        typer.echo(f"[OK] 视频合成成功!")
        typer.echo(f"  输出: {output_path}")
        typer.echo(f"  耗时: {elapsed:.1f}秒")

        # 更新项目状态
        project.video_path = output_path
        store.save_project(project)
    else:
        typer.echo("[FAIL] 视频合成失败!", err=True)
        raise typer.Exit(1)

    return output_path


@app.command()
def run(
    name: Optional[str] = typer.Argument(None, help="项目名称 (不存在则创建)"),
    skip_render: bool = typer.Option(False, "--skip-render", help="跳过渲染步骤"),
    force_render: bool = typer.Option(False, "--force-render", "-f", help="强制重新渲染"),
    fresh: bool = typer.Option(False, "--fresh", help="强制重新生成所有内容 (script/storyboard/prompts/timeline)"),
    latest: bool = typer.Option(False, "--latest", help="运行最近的项目"),
):
    """运行完整流程: 剧本 -> 分镜 -> 音频 -> 渲染 -> 合成

    支持三种调用方式:
    - ai-drama run \"题材名\"         # 创建并运行新项目
    - ai-drama run <project_id>      # 运行指定项目
    - ai-drama run --latest          # 运行最近的项目

    --fresh 标志会强制重新生成 script/storyboard/prompts/timeline，禁止复用 stale outputs。
    """
    import time

    setup_logging()

    from ..output.project_store import get_project_store
    from ..core.storyboard_manager import create_storyboard_manager
    from ..prompt_compiler import create_compiler

    CURRENT_MANIFEST = "1.2.2"

    store = get_project_store()

    # 查找项目
    project = None
    is_new = False
    is_fresh = fresh
    effective_genre = None  # 用于脚本生成的 genre

    if latest:
        # 运行最近的项目
        projects = store.list_projects()
        if not projects:
            typer.echo("[FAIL] 没有项目", err=True)
            raise typer.Exit(1)
        project = projects[0]  # 已按时间倒序
        effective_genre = project.genre
        typer.echo(f"[Latest] {project.name} [{project.id[:8]}]")
        if project.manifest_version != CURRENT_MANIFEST:
            typer.echo(f"[WARN] 项目 manifest 版本 {project.manifest_version} != {CURRENT_MANIFEST}，将强制 fresh")
            is_fresh = True
    elif name:
        # 尝试查找同名项目 (仅精确匹配 name 或完整 ID)
        project = store.load_project(name)
        guessed_genre = _guess_genre_from_name(name)
        if project:
            # 即使找到旧项目，也用 guessed_genre 更新（确保 genre 与 name 一致）
            if project.genre != guessed_genre:
                typer.echo(f"[WARN] 项目genre从 \"{project.genre}\" 更新为 \"{guessed_genre}\"")
                project.genre = guessed_genre
                store.save_project(project)
            effective_genre = guessed_genre
            typer.echo(f"[Resume] {project.name} [{project.id[:8]}]")
            if project.manifest_version != CURRENT_MANIFEST:
                typer.echo(f"[WARN] 项目 manifest 版本 {project.manifest_version} != {CURRENT_MANIFEST}，将强制 fresh")
                is_fresh = True
        else:
            # 创建新项目
            project = store.create_project(name=name, genre=guessed_genre)
            is_new = True
            effective_genre = guessed_genre
            typer.echo(f"[New] {project.name} [{project.id[:8]}] 题材: {guessed_genre}")
    else:
        typer.echo("[FAIL] 请提供项目名称或使用 --latest", err=True)
        raise typer.Exit(1)

    typer.echo(f"开始生成: {project.name}")
    typer.echo(f"=" * 40)

    total_start = time.time()

    # Step 1: 创建分镜 (如果还没有 或 --fresh)
    storyboard = None
    if is_fresh or not store.load_storyboard(project):
        typer.echo("\n[1/5] 创建分镜 (fresh)...")
        script = None
        if is_fresh:
            # 删除旧的 outputs 目录内容
            import shutil
            renders_dir = store.get_renders_dir(project)
            audio_dir = store.get_audio_dir(project)
            if renders_dir.exists():
                shutil.rmtree(renders_dir)
            renders_dir.mkdir(parents=True, exist_ok=True)
            if audio_dir.exists():
                shutil.rmtree(audio_dir)
            audio_dir.mkdir(parents=True, exist_ok=True)
            # 重新生成剧本
            typer.echo("  正在生成剧本...")
            from ..core.script_generator import ScriptGenerator
            generator = ScriptGenerator()
            script = generator.generate(
                genre=effective_genre,
                name=project.name,
                target_shots=6,
                target_duration=30,
            )
            store.save_script(project, script)
            typer.echo(f"  剧本: {script.title}")
        else:
            script = store.load_script(project)
            if not script:
                from ..core.script_generator import ScriptGenerator
                generator = ScriptGenerator()
                script = generator.generate(
                    genre=effective_genre,
                    name=project.name,
                    target_shots=6,
                    target_duration=30,
                )
                store.save_script(project, script)

        storyboard_mgr = create_storyboard_manager()
        storyboard = storyboard_mgr.create_storyboard(script)
        storyboard.project_id = project.id
        store.save_storyboard(project, storyboard)

        compiler = create_compiler(style="cinematic")
        compiler.set_project(project.id, project.output_dir, effective_genre)
        prompts = compiler.compile_batch(storyboard.shots)
        store.save_prompts(project, prompts)
        typer.echo(f"[OK] 分镜完成 - {storyboard.shot_count} 镜头")
    else:
        typer.echo(f"\n[1/5] 分镜已存在，跳过")
        storyboard = store.load_storyboard(project)

    # Step 2: 生成音频
    typer.echo("\n[2/5] 生成 TTS 音频...")
    audio_dir = store.get_audio_dir(project)
    audio_dir.mkdir(parents=True, exist_ok=True)

    # Fresh 模式或没有 timeline 就重新生成
    timeline_path = project.timeline_path
    need_audio = is_fresh or not timeline_path or not Path(timeline_path).exists()

    if need_audio:
        import asyncio
        from ..audio.tts_generator import generate_tts_for_shot

        async def _gen_audio():
            tasks = []
            for shot in storyboard.shots:
                text = shot.dialogue or shot.narration or ""
                tasks.append(generate_tts_for_shot(shot.id, text, audio_dir))
            return await asyncio.gather(*tasks, return_exceptions=True)

        results = asyncio.run(_gen_audio())

        from ..pipeline.timeline_builder import build_timeline
        timeline = build_timeline(
            project_id=project.id,
            shots=storyboard.shots,
            audio_dir=audio_dir,
            render_dir=None,
        )
        store.save_timeline(project, timeline)
        typer.echo(f"[OK] 音频完成 - {timeline.total_duration:.1f}s")
    else:
        typer.echo("[2/5] 音频已存在，跳过")

    # Step 3: 渲染
    if not skip_render:
        typer.echo("\n[3/5] 渲染图片...")
        renders_dir = store.get_renders_dir(project)
        renders_dir.mkdir(parents=True, exist_ok=True)

        # 加载 prompts
        if not project.prompts_path or not Path(project.prompts_path).exists():
            typer.echo("[FAIL] 项目没有 Prompts", err=True)
            raise typer.Exit(1)

        with open(project.prompts_path, "r", encoding="utf-8") as f:
            prompts_data = json.load(f)

        from ..renderer.comfy_renderer import ComfyRenderer
        from ..models.prompt import CompiledPrompt, PromptMetadata

        rendered = 0
        skipped = 0

        with ComfyRenderer() as renderer:
            for prompt_data in prompts_data:
                shot_id = prompt_data["shot_id"]
                existing = list(renders_dir.glob(f"{shot_id}*"))
                if existing and not force_render and not is_fresh:
                    skipped += 1
                    continue

                metadata = PromptMetadata(**prompt_data.get("metadata", {}))
                prompt = CompiledPrompt(
                    shot_id=shot_id,
                    main_prompt=prompt_data["main_prompt"],
                    negative_prompt=prompt_data["negative_prompt"],
                    metadata=metadata,
                )

                try:
                    images = renderer.render(prompt, renders_dir)
                    if images:
                        rendered += 1
                except:
                    pass

        typer.echo(f"[OK] 渲染完成 - 成功:{rendered} 跳过:{skipped}")

        # 更新 timeline 的 image_path
        timeline_path = project.timeline_path
        if timeline_path and timeline_path.exists():
            with open(timeline_path, "r", encoding="utf-8") as f:
                timeline_data = json.load(f)
            for item in timeline_data.get("items", []):
                shot_id = item["shot_id"]
                # 尝试多种文件名格式
                found = False
                for pattern in [
                    renders_dir / f"{shot_id}.png",
                    renders_dir / f"{shot_id}_0001.png",
                ]:
                    if pattern.exists():
                        item["image_path"] = str(pattern)
                        found = True
                        break
                # ComfyUI naming: shot_001_00001_.png
                if not found:
                    matches = list(renders_dir.glob(f"{shot_id}_*_.png"))
                    if matches:
                        item["image_path"] = str(matches[0])
            with open(timeline_path, "w", encoding="utf-8") as f:
                json.dump(timeline_data, f, indent=2, ensure_ascii=False)
    else:
        typer.echo("\n[3/5] 跳过渲染")

    # Step 4: 合成视频
    typer.echo("\n[4/5] 合成视频...")
    from ..integration.ffmpeg_builder import FFmpegBuilder

    with open(project.timeline_path, "r", encoding="utf-8") as f:
        timeline_data = json.load(f)

    output_name = f"{project.name}_{project.id[:8]}.mp4"
    output_path = project.output_dir / output_name

    builder = FFmpegBuilder()
    success = builder.build(
        timeline_data=timeline_data,
        renders_dir=store.get_renders_dir(project),
        audio_dir=store.get_audio_dir(project),
        output_path=output_path,
    )

    if not success:
        typer.echo("[FAIL] 视频合成失败!", err=True)
        raise typer.Exit(1)

    size_mb = output_path.stat().st_size / 1024 / 1024
    typer.echo(f"[OK] 视频完成!")

    # Step 5: 更新状态和 manifest 版本
    project.video_path = output_path
    project.status = ProjectStatus.COMPLETED
    project.manifest_version = CURRENT_MANIFEST
    store.save_project(project)

    total_elapsed = time.time() - total_start
    typer.echo(f"\n{'=' * 40}")
    typer.echo(f"[完成] {project.name}")
    typer.echo(f"  视频: {output_path}")
    typer.echo(f"  大小: {size_mb:.1f} MB")
    typer.echo(f"  时长: {timeline_data.get('total_duration', 0):.1f}s")
    typer.echo(f"  总耗时: {total_elapsed:.1f}s")

    return output_path


if __name__ == "__main__":
    app()
