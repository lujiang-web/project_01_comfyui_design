# Changelog

All notable changes to this project will be documented in this file.

## [V1.0.0] - 2026-05-21
**Static Keyframe Release** — Codename: Static Keyframe Freeze

### Render Config
- **CFG**: 7.0 → **5.8** (reduced for more stable generation)
- **Steps**: 28 → **32** (increased for better convergence)
- **Sampler**: dpmpp_2m + karras (unchanged)
- **Resolution**: 1024×1536 (unchanged)
- **KSampler Seed**: random → **character_seed^shot_index** (deterministic face consistency)
- **Checkpoint**: RealVisXL_V5.0_fp16 (unchanged)

### Anatomy Quality
- **Anatomy Negative Prompt** (`compiler.py`, `comfy_renderer.py`): Expanded from 12 to **20+ terms**
  - Added: `long neck, thin neck, distorted neck, elongated neck, bad proportions`
  - Added: `deformed fingers, malformed hands, poorly drawn hands, fused fingers, missing fingers`
  - Added: `extra digits, twisted fingers, broken fingers, disfigured, mutated limbs`
  - Added: `long torso, short legs, elongated body, disproportionate body, wrong hand shape`
  - Added: `floating lantern, hovering lantern, lantern in midair, lantern floating`
  - Added: `fingers gripping, finger overlap, hand gesture, raised hand, arm raised`

### Prompt Stabilization
- **Conflict Resolver** (`compiler.py`): Detects AND resolves warm/cool, day/night, bright/dark conflicts
  - Rule 1: Emotion light_color_temp is authoritative — strips opposing warm/cool terms
  - Rule 2: Emotion saturation is authoritative — strips opposing bright/dark terms
  - Rule 3: Night scene strips daytime terms when moonlight + daylight coexist
  - Rule 4: Night scene with neutral emotion strips warm terms (moonlight dominates)
  - Result: prompt_conflict_rate 100% → 0% on all shots

- **Lantern Grounding** (`compiler.py`): `_ground_lanterns()` auto-anchors lanterns
  - When lantern terms detected: appends `lantern mounted on wall, lantern hanging from beam, lantern on stone post, lantern grounded`
  - Prevents floating lanterns in night scenes

- **Hand-Safe Rule** (`compiler.py`): `_apply_hand_safe()` detects complex gestures
  - Triggers on: hand raised, arm raised, gripping, clutching, holding, spread fingers, etc.
  - Replaces with: `hands loosely at sides, arms relaxed, neutral hand placement, fingers relaxed`
  - Non-complex shots: appends gentle reinforcement only

- **Proportion Guard** (`compiler.py`): `_apply_proportion_guard()` adds positive reinforcement
  - Appends: `proper neck length, normal neck proportions, correct head-to-body ratio, natural body proportions, balanced figure`

### Character Consistency
- **Seed Strategy** (`comfy_renderer.py`): character_seed no longer embedded in prompt text
  - character_seed (hex, e.g. `149bc964`) converted to int, XOR with shot_index
  - Result: deterministic per-shot seed, face consistency without prompt pollution
  - Example: `149bc964` + shot_001 → `0x149bc965`

### Bug Fixes
- **manifest_version**: Bumped from 1.2.1 → **1.2.2** (both `project.py` and `app.py`)
- **V1.3.5 Rollback**: Over-constrained neck/hand rules reverted — V1.3.4 stable layer retained

### Validation Results (V1.0.0) - 2026-05-21
| Check | 古装悬疑 |
|-------|---------|
| End2End | PASS (1.9MB, 38s) |
| Total time | 166.6s |
| Render time | ~27.8s/shot |
| Conflict rate | 0% (all resolved) |
| Retry rate | 0% (all 6 shots first-attempt) |
| KSampler seed | character_seed^index (verified) |

### Known Limitations (V1.0.0)
| Issue | Severity | Status |
|-------|----------|--------|
| Finger artifacts | High | SDXL固有局限，缓解但不消除 |
| Long neck | High | CFG 5.8 + proportion guards 缓解 |
| Floating lanterns | Medium | Lantern grounding 缓解 |
| Abstract faces | Medium | character_seed 部分缓解 |
| Background detail | Medium | Steps 32 改善，无 HiRes fix |
| PPT/static feel | Medium | V2 Motion 前无法解决 |
| Fake scripts | High | LLM V2 scope |

## [V1.2.2] - 2026-05-20

### Fixed
- **FFmpeg Naming Issue** (`integration/workflow_manager.py`, `cli/app.py`): ComfyUI output naming now consistent
  - `create_keyframe_workflow` accepts `filename_prefix` parameter (V1.2.2)
  - ComfyUI SaveImage node's `filename_prefix` set to shot_id (e.g., `shot_001`)
  - Timeline update step now handles ComfyUI naming (`shot_001_00001_.png` pattern)
  - Video synthesis now works end-to-end without filename mismatch

- **Genre Resume Bug** (`cli/app.py`): `run GENRE` now correctly sets project genre
  - `_guess_genre_from_name` now used to determine genre from project name
  - Resumed projects with wrong genre are updated to match name
  - `effective_genre` passed to script generator and compiler for correct genre flow
  - `run "奇幻冒险"` and `run "古装悬疑"` now produce differentiated content

### Validation Results (V1.2.2) - 2026-05-20
| Check | 奇幻冒险 | 古装悬疑 |
|-------|---------|---------|
| End2End Synthesis | PASS (2.4MB) | PASS (2.0MB) |
| Genre Differentiation | fantasy castle env | ancient street env |
| No Naming Failure | PASS | PASS |
| manifest_version | 1.2.1 | 1.2.1 |
| Render time | ~152s | ~149s |

## [V1.2.1] - 2026-05-20

### Fixed
- **Run Resume Bug** (`cli/app.py`): `run` command no longer resumes wrong project by partial name match
  - Added `manifest_version` field to `Project` model (default "1.2.1")
  - Added `--fresh` flag to force full pipeline regeneration
  - `run` command now checks manifest version mismatch → auto-fresh
  - `run GENRE` no longer resumes unrelated genre's project

### Changed
- **Prompt Compression** (`prompt_compiler/environment_profiles.py`): Reduced environment prompts 57%
  - All 16 genre/location/time combos now target <=250 chars (was 465-594 chars)
  - Trimmed atmosphere_keywords to 2 items, ambient_conditions to 1
  - Trimmed practical_lights to 1 item, light_qualities to 1
  - Trimmed background/foreground to 1 item each
  - Average environment prompt: ~205 chars (was ~483 chars)

### Added
- **Prompt Consistency Audit** (`prompt_compiler/compiler.py`): Automatic conflict detection
  - `check_prompt_conflicts()` detects warm+cool and bright+dark contradictions
  - Logs `prompt_conflict_detected` warning with shot_id and conflict types
  - Covers: warm/cool lighting, bright/dark atmosphere terms

### Benchmark Results (V1.2.1) - 2026-05-20
| Metric | V1.2 | V1.2.1 | Delta |
|--------|------|--------|-------|
| Render time (6 shots) | 360s | ~195s | **-46%** |
| Per-shot render | ~60s | ~32.5s | **-46%** |
| Environment prompt | ~483 chars | 200-212 chars | **-57%** |
| Main prompt | ~1702 chars | 872-1001 chars | **-41%** |
| GPU | RTX 4060 Ti 8GB | RTX 4060 Ti 8GB | same |
| VRAM used | ~4.5GB | ~4GB | -0.5GB |

### Validation Lite Results (V1.2.1) - 2026-05-20
- 奇幻冒险 fresh render: manifest=1.2.1, 6 renders OK, env=205 chars
- 古装悬疑 fresh render: manifest=1.2.1, 6 renders OK, env=212 chars
- Fresh pipeline: Working - prompts regenerated with --fresh
- Conflict detection: Firing on all shots (warm+cool, bright+dark)
- ComfyUI filename issue: Renders OK but synthesis fails (known issue)

### Known Issues (V1.2.1)
- Prompt conflict detection fires on all shots: warm (emotion) vs cool/cold/moonlight (environment)
  - Root cause: emotion_profiles inject warm terms; environment_profiles inject cold/cool terms
  - Impact: Mild prompt contradictions, not render errors
  - Fix needed: Coordinate emotion + environment lighting temperature (V1.3)
- Genre differentiation limited by fake script generator: all genres produce palace/interior content
  - Environment profiles ARE genre-differentiated by code, but fake scripts always use palace locations
  - Fix needed: Real LLM script generation (V2)
- Video synthesis fails due to ComfyUI filename mismatch (shot_00112_.png vs shot_001.png)
  - Known issue from LIMITATIONS.md - ComfyUI client rename not yet implemented
  - Fix needed: Automatic rename in comfyui_client (V1.3)
- Validation Lite (奇幻冒险 + 古装悬疑) pending ComfyUI availability

## [V1.2.0] - 2026-05-20

### Added
- **Character Identity Layer** (`core/character_identity.py`): Rich character identity beyond gender/lock
  - Archetype detection: hero, villain, love_interest, mentor, victim, neutral
  - Archetype pose and expression prompts for prompt injection
  - Hair style presets by gender and archetype
  - Facial feature descriptors for bone structure and skin
- **Emotion-aware Rendering** (`prompt_compiler/emotion_profiles.py`): Emotion-driven rendering control
  - Emotion profiles for 6 moods: 紧张, 悬疑, 浪漫, 温馨, 悲伤, 愤怒, normal
  - Per-emotion: lighting (primary, secondary, contrast, color temp)
  - Per-emotion: framing (shot preference, focal length, depth of field, focus point)
  - Per-emotion: composition (rule of thirds, headroom, looking space)
  - Per-emotion: color grade (palette, saturation, color grade like teal orange)
  - Per-emotion: atmosphere keywords and tension level
- **Scene-aware Environment System** (`prompt_compiler/environment_profiles.py`): Genre-specific environments
  - Full environment profiles for all 4 genres × indoor/outdoor × day/night
  - Environmental elements: architecture, period, atmosphere, props, background
  - Practical lights: lanterns, candles, torches, neon based on genre
  - Light qualities: volumetric, god rays, bokeh, chiaroscuro per scene
- **Subtitle Quality Upgrade** (`prompt_compiler/subtitle_formatter.py`): Smart subtitle formatting
  - Automatic sentence splitting on Chinese punctuation (。！？)
  - Line wrapping with 18 char/line limit for 9:16 aspect ratio
  - Force-split for overly long segments
  - SRT export support with proper time formatting
  - Timing polish with minimum gap and duration enforcement
- **Genre-aware BGM Profiles** (`prompt_compiler/bgm_profiles.py`): Music mood descriptors
  - BGM profiles per genre × mood combination
  - Instrumentation: orchestral, chinese traditional, piano, electronic
  - Emotional tone and scene tags for prompt enhancement
  - Intensity curve and dynamic range descriptors

### Changed
- **PromptCompiler.compile()**: Now uses V1.2 environment_profiles and emotion_profiles
- **ProjectCharacterRegistry**: Integrates archetype, hair, and facial features from character_identity
- **TimelineBuilder**: Uses SubtitleFormatter for smart subtitle construction

### V1 Validation Findings (2026-05-20)
- V1.2 prompts avg 1,702 chars combined (vs V0.3: 483 chars) — **3.5x growth**
- Environment profile: 483 chars/shot — risk of descriptor overload
- Render time: ~360s V1.2 vs ~240s V0.3 — ~50% slower
- `run` command reuses existing project prompts instead of regenerating — use `--force`
- Only 1 of 4 validation runs produced verified V1.2 prompts.json (others had stale V0.3)
- SRT subtitle export: confirmed working
- `LIMITATIONS.md` updated with new findings (prompt overconstraint, run resume bug)

## [V1.1.0] - 2026-05-20

### Added
- **Genre Style System** (`prompt_compiler/genre_styles.py`): Genre-specific cinematic style presets
  - 奇幻冒险: epic fantasy aesthetic, magical atmosphere, volumetric lighting
  - 古装悬疑: ancient chinese aesthetic, ink wash influence, atmospheric depth
  - 都市言情: modern aesthetic, warm tones, bokeh, romantic color grading
  - 穿越复仇: period drama aesthetic, chiaroscuro lighting, emotional depth
- **Camera Profiles** (`prompt_compiler/camera_profiles.py`): Genre-specific camera language
  - 奇幻冒险: wide cinematic, dynamic movement, tracking shots
  - 古装悬疑: intimate framing, subtle movement, dramatic reveal
  - 都市言情: soft framing, romantic, shallow depth
  - 穿越复仇: dramatic tension, high contrast, close-up emphasis
- **Character Seed Consistency**: `character_seed` added to CharacterLock for face stability

### Changed
- **PromptCompiler**: Now uses genre_styles instead of generic cinematic base
- **PromptCompiler**: Now uses camera_profiles for genre-aware camera language
- **Character prompt**: Now includes `seed: XXXXXXXX` for face consistency

## [V0.3.0] - 2026-05-20

### Added
- **ai-drama entry point**: New CLI alias alongside ai-short-drama
- **Regression test suite**: 25 tests covering gender detection, costume themes, project isolation
- **VERSION.md**: Version history and freeze declaration
- **LIMITATIONS.md**: Known limitations document

### Changed
- **ProjectCharacterRegistry**: Replaced global singleton with per-project registry
- **Genre-aware costumes**: Different genres now produce different outfits
- **Gender detection keywords**: Added 捕快, 冒险者, 嫌疑人, 侠女, 妖女, etc.

### Fixed
- Gender detection now correctly identifies 捕快 as male
- Character outfits now vary by genre instead of always "elegant night dress"
- Male characters (王爷, 冒险者, 嫌疑人) now correctly render as male

## [V0.2.0] - 2026-05-20

### Added
- **Character Locks**: `gender_lock`, `face_lock`, `outfit_lock` in prompts.json for character consistency
- **Shot Type Distribution**: Fixed 6-shot ratio (2 closeup, 2 medium, 1 wide, 1 reaction)
- **Enhanced Negative Prompt**: Added `duplicate face`, `multiple faces`, `extra head`, `merged face`, `extra body`
- **Stronger Wide Shot**: `full body`, `wide cinematic framing`, `environment visible`, `room visible`
- **Prompt Deduplication**: Removed redundant style stackings
- **CLI `run` command**: Single command for full pipeline
- **CLI `status -v`**: Verbose mode with video size and timeline details
- **FFmpeg via imageio-ffmpeg**: No longer requires system FFmpeg installation

### Fixed
- `_guess_shot_type`: Now uses global shot index instead of per-scene index
- DialogueConverter: No Chinese text in visual descriptions
- `CharacterLock.from_shot`: Fixed as module-level function `create_character_lock_from_shot`

## [V0.1.0] - 2026-05-19

### Added
- Full pipeline: script → storyboard → prompts → render → synthesize
- ComfyUI integration with workflow loading
- Edge TTS voice synthesis
- FFmpeg video assembly
- Timeline building with audio duration priority
- 6 fixed shot types with camera movements
- PromptCompiler with modular style/camera/emotion injection
- Character consistency via DialogueConverter
- Project persistence to JSON files
