# Dev Log

## V0 Architecture Decisions

### Why ComfyUI over direct API?
- ComfyUI provides workflow versioning and visual debugging
- Pre-built SDXL pipelines with KSampler already tuned
- Workflow JSON is portable across installations
- No need to manage model loading, VAE, upscale chains

### Why Edge TTS over API-based TTS?
- No API key required
- Works offline after initial install
- Neural voices are perceptually acceptable
- Edge TTS helper handles duration metadata

### Why JSON persistence over database?
- Zero infrastructure
- Human-readable and debuggable
- Git-compatible for project snapshots
- V0 scope: single-user, local-only

### Why FFmpeg over moviepy?
- FFmpeg handles complex filtergraphs (Ken Burns, subtitles)
- moviepy is slow and memory-heavy for long videos
- FFmpeg subprocess is battle-tested on Windows

## Known Issues (V0)

1. **Gender drift across shots**: CharacterLock locks the first character but male/female visual descriptions can still appear in later shots
2. **No BGM**: Audio track is only TTS dialogue
3. **No subtitles burned in**: Subtitles exist in timeline but not overlaid on video
4. **Render naming**: ComfyUI output naming (shot_00004_.png) requires manual rename
5. **No LoRA/ControlNet/IPAdapter**: V0 scope locked

## Prompt Engineering Notes

### What works
- `cinematic still frame, high quality, detailed face` as prefix
- Emotion-specific action descriptors: `eyes widening in surprise`, `standing tall with resolve`
- Time-of-day outfit logic: `elegant night dress` vs `casual clothing`
- Duplicate "dramatic shadows" in mood+lighting causes over-weighting → removed

### What doesn't work (yet)
- Multiple character prompts: `1girl, 1boy` causes identity blending
- Chinese text in prompts: SDXL treats it as noise
- `merged face` quality issues: sometimes produces half-faces

## V0.1 → V0.2 Quality Patches

### Patch 1: Character Lock
- First shot registers character type (gender/face/outfit)
- Subsequent shots reuse locked values in `character_prompt` field
- `DialogueConverter` still uses `character_name` for gender → produces "young man" even when locked to "1girl"

### Patch 2: Shot Type Distribution
- Distribution table per total shots (5, 6, etc.)
- Each shot type gets explicit position: shot[0]=CLOSE_UP, shot[1]=MEDIUM, etc.
- Per-scene index bug caused wrong distribution → fixed to global index

### Patch 3: Chinese Text Removal
- Verified: DialogueConverter already outputs English-only visual descriptions
- No Chinese text appears in prompts.json main_prompt field

## V0.2 A/B/C Patches

### Patch A: Negative Prompt
Added: `duplicate face, multiple faces, extra head, merged face, extra body`

### Patch B: Wide Shot
Strengthened ESTABLISHING shot type with `full body, wide cinematic framing, environment visible, room visible`

### Patch C: Deduplication
- `build_character_prompt_with_lock`: removed `detailed face` (already in base_style)
- EmotionStyle `LIGHTING_MAP["悬疑"]`: removed `dramatic shadows` (duplicate of mood_map)
