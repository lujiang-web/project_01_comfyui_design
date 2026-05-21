# AI Short Drama Generator - Project State

## 1. Current Version

**V1.0.0** — FROZEN (2026-05-21)
**Codename**: Static Keyframe Release
**Manifest**: `Project.manifest_version = "1.2.2"` (not further bumped — pipeline stable)

---

## 2. Completed Milestones

### V0 (2026-05-19)
- Full pipeline: script → storyboard → prompts → render → synthesize
- ComfyUI integration with workflow loading
- Edge TTS voice synthesis
- FFmpeg video assembly
- Timeline building with audio duration priority
- 6 fixed shot types with camera movements
- PromptCompiler with modular style/camera/emotion injection
- Character consistency via CharacterLock (gender_lock, face_lock, outfit_lock)
- Project persistence to JSON files

### V1.1 (2026-05-20)
- **Genre Style System** (`prompt_compiler/genre_styles.py`): Genre-specific cinematic presets
  - 奇幻冒险: epic fantasy aesthetic, magical atmosphere, volumetric lighting
  - 古装悬疑: ancient chinese aesthetic, ink wash influence, atmospheric depth
  - 都市言情: modern aesthetic, warm tones, bokeh, romantic color grading
  - 穿越复仇: period drama aesthetic, chiaroscuro lighting, emotional depth
- **Camera Profiles** (`prompt_compiler/camera_profiles.py`): Genre-specific camera language
- **Character Seed Consistency**: `character_seed` added to CharacterLock for face stability
- **CLI `run` command**: Single command for full pipeline

### V1.2 (2026-05-20)
- **Character Identity Layer** (`core/character_identity.py`): Archetype detection, pose/expression prompts, hair presets, facial features
- **Emotion-aware Rendering** (`prompt_compiler/emotion_profiles.py`): 7 emotion profiles with per-emotion lighting/framing/color grade
- **Scene-aware Environment System** (`prompt_compiler/environment_profiles.py`): Genre-specific environments with architecture, atmosphere, props, lighting
- **Subtitle Quality Upgrade** (`prompt_compiler/subtitle_formatter.py`): Smart sentence splitting, 18 char/line wrap, SRT export
- **Genre-aware BGM Profiles** (`prompt_compiler/bgm_profiles.py`): Music mood descriptors per genre × mood

### V1.2.1 (2026-05-20)
- **Run Resume Bug Fix**: `manifest_version` field, `--fresh` flag, version mismatch auto-fresh
- **Prompt Compression**: Environment prompts reduced 57% (465-594 → 179-219 chars, all ≤250)
- **Prompt Consistency Audit**: `check_prompt_conflicts()` detects warm+cool and bright/dark conflicts

### V1.2.2 (2026-05-20)
- **FFmpeg Naming Fix**: ComfyUI filename pattern `shot_001_00001_.png` now handled throughout pipeline
- **Genre Resume Fix**: `effective_genre` from `_guess_genre_from_name()`, resumed projects updated to correct genre

### V1.3.x (2026-05-21)
- **Render Config**: CFG 7.0→5.8, Steps 28→32 (stability over detail)
- **Anatomy Negative Prompt**: 20+ terms covering fingers, neck, limbs, proportions, lantern float
- **Prompt Conflict Resolver** (`compiler.py`): `resolve_conflicts()` actively strips warm/cool/day/night contradictions
- **KSampler Seed**: `character_seed^shot_index` — face-consistent deterministic seed, no seed in prompt text
- **Lantern Grounding** (`_ground_lanterns()`): Anchors lanterns to wall/beam/post
- **Hand-Safe Rule** (`_apply_hand_safe()`): Replaces complex gestures with safe neutral placements
- **Proportion Guard** (`_apply_proportion_guard()`): Adds positive reinforcement for neck/body ratio
- **V1.3.5 Rollback**: Over-constrained neck/hand rules reverted — V1.3.4 stable layer retained

---

## 3. Current Architecture

### Project Directory
```
src/ai_short_drama/
├── main.py
├── config.py
├── cli/
│   └── app.py              # All CLI commands (Typer)
├── models/
│   ├── project.py         # Project model with manifest_version
│   ├── script.py          # Script, Act, Scene, Dialogue
│   ├── storyboard.py      # Shot, Storyboard, ShotType, CameraMovement
│   └── prompt.py          # CompiledPrompt, PromptMetadata, character_seed
├── core/
│   ├── script_generator.py # Genre-specific fake templates (LLM is V2 scope)
│   ├── storyboard_manager.py
│   ├── character_identity.py  # Archetype, hair, facial features
│   ├── character_registry.py # Per-project character registry
│   └── schema_validator.py
├── prompt_compiler/
│   ├── compiler.py        # PromptCompiler + resolve_conflicts() + _ground_lanterns() + _apply_hand_safe() + _apply_proportion_guard()
│   ├── base_style.py
│   ├── camera_style.py
│   ├── emotion_style.py
│   ├── genre_styles.py    # Genre cinematic presets
│   ├── camera_profiles.py # Genre camera language
│   ├── emotion_profiles.py # Emotion-driven rendering
│   ├── environment_profiles.py # Genre-specific environments
│   ├── character_injector.py
│   ├── dialogue_converter.py
│   ├── subtitle_formatter.py
│   └── bgm_profiles.py
├── integration/
│   ├── comfyui_client.py  # ComfyUI REST API client
│   ├── workflow_manager.py # Workflow loading + steps/cfg params
│   └── ffmpeg_builder.py
├── renderer/
│   ├── base_renderer.py
│   └── comfy_renderer.py  # Seed derivation, expanded negative, DEFAULT_STEPS=32, DEFAULT_CFG=5.8
├── audio/
│   └── tts_generator.py
├── pipeline/
│   └── timeline_builder.py
├── output/
│   └── project_store.py
└── utils/
    └── logging.py

workflows/
└── base_keyframe.json     # steps=${steps}, cfg=${cfg}, seed=${seed} placeholders
```

### Pipeline (5 steps)
```
1. Script Generator (fake genre templates)
   → script.json

2. Storyboard Manager
   → storyboard.json (6 shots)

3. Prompt Compiler (V1.3.x stable rules)
   → prompts.json (6 CompiledPrompts, conflicts resolved, grounded, hand-safe)

4. ComfyUI Renderer (CFG 5.8, Steps 32, character_seed^shot_index)
   → renders/shot_001_00004_.png (6 images)

5. FFmpeg Synthesizer
   → video.mp4 (38s, 9:16, 24fps)
```

---

## 4. Stable Decisions

**Frozen Constraints:**

- **Static keyframe only** — No Motion/Movement before V2
- **CLI only** — No Web/API server before V2
- **RealVisXL V5.0** — No checkpoint change before V2
- **No LoRA** — No LoRA before V2
- **No architecture rewrite** — Static keyframe + ComfyUI frozen for V1
- **4060 8GB target** — VRAM budget for SDXL
- **9:16 vertical** — 1024×1536 resolution
- **4 genres** — 奇幻冒险, 古装悬疑, 都市言情, 穿越复仇
- **6 shots, 38s, 24fps** — Fixed production spec
- **Template scripts** — LLM integration V2 scope
- **Character locks** — gender_lock, face_lock, outfit_lock per character
- **KSampler seed** — character_seed^shot_index (V1.3.1+)

---

## 5. V1.0.0 Render Quality

### Configuration (V1.3.4 Stable Layer)
| Parameter | Value |
|-----------|-------|
| Checkpoint | RealVisXL_V5.0_fp16.safetensors |
| CFG | 5.8 |
| Steps | 32 |
| Sampler | dpmpp_2m + karras |
| Resolution | 1024×1536 |
| KSampler Seed | character_seed^shot_index |
| Negative | 20+ anatomy terms |
| Conflicts | Resolved (0% rate) |
| Lantern | Grounded (wall/beam/post) |
| Hands | Safe neutral placement |

### Performance (V1.0.0)
| Metric | Value |
|--------|-------|
| 6-shot render | ~166s |
| Per-shot | ~27.8s |
| MP4 size | ~1.9MB |
| Duration | 38s |
| Success rate | 6/6 first attempt |

### Known Limitations (Acknowledged in LIMITATIONS.md)
| Issue | Severity | Mitigation |
|-------|----------|------------|
| Finger畸形 | High | 20+ anatomy negative, CFG 5.8 — reduces but not eliminated |
| 长脖子 | High | Proportion guards + CFG 5.8 — reduces but not eliminated |
| 悬浮灯笼 | Medium | Lantern grounding rules — reduces but not eliminated |
| 抽象脸 | Medium | character_seed^index — partial缓解 |
| 背景细节差 | Medium | Steps 32 helps, no HiRes fix |
| PPT感 | Medium | Static frames only, V2 Motion 前无法解决 |

---

## 6. V1 Freeze Rules

**Do NOT:**
- Do NOT add Motion / Movement — V2 scope only
- Do NOT add Web / API server — V2 scope only
- Do NOT change SDXL checkpoint — stay on RealVisXL until V2
- Do NOT add LoRA support — V2 scope only
- Do NOT rewrite architecture — frozen for V1
- Do NOT make prompt/proMPT engineering changes without evidence they help

**Do:**
- **Bug fixes only** — no new features
- **`--fresh` for clean runs** — force regeneration
- **manifest_version check** — detects stale outputs
- **V1.3.4 stable layer** — do not change prompt rules without user approval

---

## 7. Test Commands

```bash
# Full pipeline
python -m ai_short_drama run "古装悬疑" --fresh
python -m ai_short_drama run "奇幻冒险" --fresh
python -m ai_short_drama run "都市言情" --fresh
python -m ai_short_drama run "穿越复仇" --fresh

# Individual steps
python -m ai_short_drama generate-script "古装悬疑"
python -m ai_short_drama create-storyboard <project_id>
python -m ai_short_drama render <project_id> -f
python -m ai_short_drama synthesize-video <project_id>

# Status
python -m ai_short_drama list
python -m ai_short_drama status <project_id> -v

# ComfyUI
python -m ai_short_drama test-comfy
python -m ai_short_drama test-render -p "1girl, ancient palace, cinematic"
```

---

## 8. V1.0.0 Validation Snapshot (2026-05-21)

### 古装悬疑 V1 RC
| Check | Result |
|-------|--------|
| End2End | PASS (1.9MB, 38s) |
| Total time | 166.6s |
| Per-shot | ~27.8s |
| Conflict rate | 0% (all resolved) |
| Retry rate | 0% (6/6 first attempt) |
| KSampler seed | character_seed^index (verified) |

### V1.0.0 Scope
- **Frozen**: V1.0.0 is frozen as of 2026-05-21
- **Allowed**: Bug fixes, documentation, performance within same architecture
- **Prohibited**: Motion, Web, checkpoint change, LoRA, new features

---

*Last updated: 2026-05-21*
