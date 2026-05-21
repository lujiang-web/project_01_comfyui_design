# Known Limitations

## AI Short Drama Generator V1 RC

---

## 1. Render Quality — Finger / Neck / Prop Artifacts

**Issue**: RealVisXL V5.0 (SDXL-based) has known anatomical generation weaknesses.

**Known artifacts (V1 RC confirmed):**
- **Malformed fingers**: Extra digits, fused fingers, missing fingers — especially in medium/wide shots
- **Long neck**: Common in full-body shots, particularly with wide hanfu costumes
- **Abstract faces**: Some shots show distorted or duplicated faces, especially in crowd/low-light scenes
- **Floating props**: Lanterns may appear suspended in midair without visible support
- **Weak background detail**: Out-of-focus or blurry background elements

**Mitigations applied (V1.3.1+):**
- Anatomy negative prompt expanded with 15+ specific terms (neck, fingers, limbs)
- CFG reduced from 7.0 → 5.8 for more stable generation
- Steps increased from 28 → 32 for better convergence
- Lantern grounding rules: "lantern mounted on wall, lantern on stone post"
- Conflict resolver removes warm/cool contradictions before rendering
- KSampler seed from character_seed^shot_index for face consistency

**Residual risk**: Mitigations reduce probability but do not eliminate artifacts. Fingers and neck remain the highest-risk areas for SDXL.

**Fix**: Flux or other more anatomy-capable model (V2 scope)

---

## 2. Script Generation — Fake Templates

**Issue**: Scripts are generated from hardcoded genre templates, not a real LLM.

**Impact**: All projects within the same genre get identical or near-identical scripts and character names.

**Workaround**: `--fresh` forces regeneration but content is template-based only.

**Fix**: LLM integration (V2)

---

## 3. Character Gender Detection — Keyword Based

**Issue**: Gender is detected via keyword matching on character names.

**Impact**: Unrecognized names default to `1adult`.

**Workaround**: Use standard Chinese character names (女主, 男主, 王爷, 捕快, etc.)

**Fix**: LLM-based gender inference (V2)

---

## 4. Costume Themes — 4 Hardcoded Sets

**Issue**: Only 4 genre-specific costume themes exist.

**Fix**: Expandable costume registry (V2)

---

## 5. Video Feel — Static Frames (PPT Effect)

**Issue**: All shots are static keyframes. No camera motion, no subject motion.

**Impact**: Output feels like animated slides rather than a film.

**Fix**: Motion/Movement keyframes (V2 scope)

---

## 6. Prompt Conflicts — Temperature Contradictions

**Issue**: Environment profiles can produce warm+cool and day+night within the same prompt.

**Mitigation**: V1.3.1+ conflict resolver strips contradictions using emotion profile as authority.

**Status**: All shots now resolve conflicts before rendering (verified in V1.3.1+ logs).

---

## 7. KSampler Seed — Random vs Character-Consistent

**Issue**: Before V1.3.1, KSampler seed was fully random, causing face inconsistency across shots.

**Fix**: V1.3.1 introduced character_seed^shot_index for deterministic face-consistent seeding.

---

## 8. FFmpeg Naming — ComfyUI Counter Suffix

**Issue**: ComfyUI outputs `shot_001_00003_.png` instead of `shot_001.png`.

**Fix**: Timeline builder uses glob to find actual filenames. Filename display not user-facing.

---

## 9. Audio-Image Sync — Timeline Drift Risk

**Issue**: TTS audio duration is estimated, not measured from playback.

**Fix**: Timeline builder prioritizes audio duration; drift risk is low at ~3s/shot.

---

## Summary Table

| Limitation | Severity | Status | Fix |
|------------|----------|--------|-----|
| Finger artifacts | High | Mitigated (negative prompt + CFG 5.8) | V2 |
| Long neck | High | Mitigated (proportion guards + CFG 5.8) | V2 |
| Floating lanterns | Medium | Mitigated (lantern grounding rules) | V2 |
| Abstract faces | Medium | Partially mitigated | V2 |
| Weak background | Medium | Steps 32 helps, no HiRes fix | V2 |
| Fake scripts | High | Unchanged | V2 |
| Gender detection | Medium | Unchanged | V2 |
| 4 costume themes | Medium | Unchanged | V2 |
| PPT/static feel | Medium | Unchanged | V2 |
| Prompt conflicts | Low | **FIXED** (resolver active) | Done |
| KSampler seed | Medium | **FIXED** (character_seed^index) | Done (V1.3.1) |
| FFmpeg naming | Low | **FIXED** (glob handles it) | Done |
| Audio sync | Low | Unchanged | V2 |

---

## V1 RC Usage

- **4 genres only**: 穿越复仇, 都市言情, 奇幻冒险, 古装悬疑
- **Use standard character names**: 女主, 男主, 王爷, 捕快, etc.
- **Accept anatomical artifacts**: Fingers and neck are model-level limitations
- **Static output**: No motion; film-like feel requires V2
- **Windows only**: No Linux/macOS support
