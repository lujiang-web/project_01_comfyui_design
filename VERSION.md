# Version Document

## AI Short Drama Generator - V1.0.0 Freeze

**Current Version**: V1.0.0
**Status**: FROZEN (2026-05-21)
**Codename**: Static Keyframe Release
**Hardware Target**: RTX 4060 Ti 8GB, Windows 11

---

## Version History

### V1.0.0 - 2026-05-21
**Static Keyframe Release**

- **Checkpoint**: RealVisXL_V5.0_fp16.safetensors (SDXL-based)
- **Render Config**: CFG 5.8, Steps 32, dpmpp_2m + karras, 1024×1536
- **KSampler Seed**: character_seed^shot_index (deterministic face consistency)
- **Prompt Conflict Resolver**: Removes warm/cool, day/night, bright/dark contradictions
- **Anatomy Negative**: 15+ terms covering neck, fingers, limbs, proportions
- **Lantern Grounding**: Anchors lanterns to wall/beam/post (no floating)
- **4 Genres**: 穿越复仇, 古装悬疑, 都市言情, 奇幻冒险
- **6 shots, 38s, 24fps, 9:16 vertical MP4**

**Key Fixes Over V0**:
- Character seed for face consistency across shots
- Genre-specific environment/camera/emotion profiles
- Prompt conflict detection and resolution
- Manifest version for stale output detection
- `--fresh` flag for clean pipeline regeneration
- ComfyUI filename handling (glob-based)

**Known Limitations**:
- Finger artifacts: SDXL model-level limitation, mitigated but not eliminated
- Long neck: CFG 5.8 + proportion guards reduce probability
- Floating lanterns: Lantern grounding rules reduce but don't eliminate
- Abstract faces: character_seed helps, not fully solved
- Background detail: Steps 32 helps, no HiRes fix
- PPT/static feel: V2 Motion scope
- Fake scripts: LLM integration V2 scope

---

### V0.3.0 - 2026-05-20
**Project Isolation Release**

- ProjectCharacterRegistry: Each project isolated via `characters.json`
- Genre-aware Costumes: Outfit determined by genre
- Gender Detection: Improved keyword list
- Script Templates: Fake scripts differ by genre

---

### V0.2.0 - 2026-05-20
**Quality Patch Release**

- Character Locks: gender_lock, face_lock, outfit_lock in prompts.json
- Shot Type Distribution: Fixed 2 closeup, 2 medium, 1 wide, 1 reaction
- Enhanced Negative Prompt
- CLI `run` command

---

### V0.1.0 - 2026-05-19
**Initial Release**

- Full pipeline: script → storyboard → prompts → render → synthesize
- ComfyUI integration
- Edge TTS
- FFmpeg

---

## V1.0 Freeze Scope

### Included in V1.0
- [x] CLI interface (Typer)
- [x] ComfyUI workflow integration (RealVisXL V5.0)
- [x] Edge TTS voice synthesis
- [x] FFmpeg video synthesis (9:16, 24fps)
- [x] Project-based persistence (JSON)
- [x] Character registry (per-project, per-shot)
- [x] Genre-specific prompts (4 genres)
- [x] Emotion-driven lighting/color
- [x] 6-shot fixed structure
- [x] Prompt conflict resolver
- [x] KSampler seed strategy (character_seed^shot_index)
- [x] Lantern grounding rules
- [x] Anatomy negative prompt expansion
- [x] 15项 neck/finger/limb negative + 5项 proportion negative
- [x] CFG 5.8 / Steps 32

### Excluded from V1.0 (V2)
- [ ] Real LLM script generation
- [ ] Web UI
- [ ] Motion / Movement keyframes
- [ ] Parallel rendering
- [ ] Custom resolution / fps / shot count
- [ ] LoRA support
- [ ] Flux / other checkpoint models
- [ ] HiRes Fix / tile-based upscale
- [ ] Multi-character per shot
- [ ] Cross-platform (Linux/macOS)

---

## Freeze Declaration

This codebase is **FROZEN** as of 2026-05-21 as V1.0.0.

**Allowed changes:**
- Bug fixes (no new features)
- Documentation updates
- Performance profiling and tuning within same architecture

**Prohibited changes:**
- No Motion / Movement — V2 scope
- No Web / API server — V2 scope
- No checkpoint / LoRA changes — V2 scope
- No architecture rewrite — frozen for V1
- No new genres without planning
