"""Subtitle Formatter - V1.2

Subtitle quality upgrade with:
- Automatic sentence splitting
- Timing polish
- Line wrapping
"""
import re
from dataclasses import dataclass
from typing import Optional, List


# Max characters per subtitle line (9:16 aspect ratio)
MAX_CHARS_PER_LINE = 18
MAX_CHARS_TOTAL = 36

# Chinese sentence-ending punctuation
SENTENCE_ENDINGS = r'[。！？!?]'
SENTENCE_PAUSES = r'[,，;；:：、]'


@dataclass
class SubtitleLine:
    """Single subtitle line with timing"""
    text: str
    start_time: float
    end_time: float

    def __str__(self) -> str:
        return self.text


@dataclass
class FormattedSubtitle:
    """Complete formatted subtitle with multiple lines"""
    lines: List[SubtitleLine]
    shot_id: str

    @property
    def display_text(self) -> str:
        """Get text with line breaks for display"""
        return "\n".join(line.text for line in self.lines)


class SubtitleFormatter:
    """V1.2 Subtitle Formatter"""

    def __init__(
        self,
        max_chars_per_line: int = MAX_CHARS_PER_LINE,
        max_chars_total: int = MAX_CHARS_TOTAL,
    ):
        self.max_chars_per_line = max_chars_per_line
        self.max_chars_total = max_chars_total

    def format(
        self,
        text: str,
        start_time: float,
        duration: float,
        character_name: Optional[str] = None,
    ) -> FormattedSubtitle:
        """Format subtitle with auto-splitting and line wrapping

        Args:
            text: Raw subtitle text (may include character name prefix)
            start_time: Start time in seconds
            duration: Duration in seconds
            character_name: Optional character name to prefix

        Returns:
            FormattedSubtitle with properly split lines
        """
        # Extract clean text (remove character name if embedded)
        clean_text = self._extract_dialogue(text)

        # Split into logical segments
        segments = self._split_into_segments(clean_text)

        # Wrap each segment into lines
        lines = self._create_subtitle_lines(segments, start_time, duration)

        return FormattedSubtitle(lines=lines, shot_id="")

    def _extract_dialogue(self, text: str) -> str:
        """Extract clean dialogue from subtitle text"""
        if not text:
            return ""

        # Remove common prefixes like "女主:" "男主:" etc.
        text = re.sub(r'^(女主|男主|配角|旁白|冒险者|捕快|嫌疑人|王爷)[：:]\s*', '', text)
        text = re.sub(r'^(她|他|它)\s+', '', text)

        return text.strip()

    def _split_into_segments(self, text: str) -> List[str]:
        """Split text into logical sentence segments"""
        if not text:
            return []

        segments = []

        # First split by sentence endings
        parts = re.split(SENTENCE_ENDINGS, text)

        for i, part in enumerate(parts):
            part = part.strip()
            if not part:
                continue

            # If segment is too long, try to split by pauses
            if len(part) > self.max_chars_total:
                sub_segments = self._split_by_pauses(part)
                segments.extend(sub_segments)
            else:
                segments.append(part)

            # Add punctuation back (except for last segment)
            if i < len(parts) - 1 and part:
                # Check what ending punctuation was after this part
                ending_match = re.search(r'[。！？!?]', text[text.find(part) + len(part):])
                if ending_match:
                    segments[-1] += ending_match.group(0)

        return [s for s in segments if s.strip()]

    def _split_by_pauses(self, text: str) -> List[str]:
        """Split long text by pauses (commas, etc.)"""
        if len(text) <= self.max_chars_total:
            return [text]

        parts = re.split(SENTENCE_PAUSES, text)
        result = []
        current = ""

        for part in parts:
            part = part.strip()
            if not part:
                continue

            test = current + ("，" if current else "") + part
            if len(test) <= self.max_chars_total:
                current = test
            else:
                if current:
                    result.append(current)
                # Check if single part is still too long
                if len(part) > self.max_chars_total:
                    # Force split in middle
                    result.extend(self._force_split(part))
                else:
                    current = part

        if current:
            result.append(current)

        return [s for s in result if s]

    def _force_split(self, text: str) -> List[str]:
        """Force split text that couldn't be split by punctuation"""
        result = []
        while len(text) > self.max_chars_total:
            # Try to find a natural break point around 15-18 chars
            split_pos = self.max_chars_per_line
            for i in range(split_pos, max(5, split_pos - 10), -1):
                if text[i-1] in '的了是在和也与人这那有就但而于':
                    split_pos = i
                    break
            result.append(text[:split_pos])
            text = text[split_pos:]
        if text:
            result.append(text)
        return result

    def _create_subtitle_lines(
        self,
        segments: List[str],
        start_time: float,
        duration: float,
    ) -> List[SubtitleLine]:
        """Create subtitle lines with timing"""
        if not segments:
            return [SubtitleLine(text="", start_time=start_time, end_time=start_time + duration)]

        # Distribute duration across segments
        total_len = sum(len(s) for s in segments)
        if total_len == 0:
            return [SubtitleLine(text="", start_time=start_time, end_time=start_time + duration)]

        lines = []
        current_time = start_time

        for segment in segments:
            segment_duration = (len(segment) / total_len) * duration
            # Ensure minimum duration of 1 second per line
            segment_duration = max(segment_duration, 1.0)

            # Wrap segment into lines
            wrapped_lines = self._wrap_line(segment)

            line_duration = segment_duration / len(wrapped_lines) if wrapped_lines else segment_duration

            for wrapped in wrapped_lines:
                end_time = current_time + line_duration
                lines.append(SubtitleLine(
                    text=wrapped,
                    start_time=current_time,
                    end_time=end_time,
                ))
                current_time = end_time

        # Adjust last line to exactly match duration
        if lines:
            lines[-1].end_time = start_time + duration

        return lines

    def _wrap_line(self, text: str) -> List[str]:
        """Wrap text into lines respecting max chars per line"""
        if not text:
            return [""]

        lines = []
        current_line = ""

        for char in text:
            if len(current_line) >= self.max_chars_per_line:
                # Try to find break point
                lines.append(current_line)
                current_line = char
            else:
                current_line += char

        if current_line:
            lines.append(current_line)

        return lines if lines else [""]


def format_subtitle(
    text: str,
    start_time: float,
    duration: float,
    character_name: Optional[str] = None,
) -> FormattedSubtitle:
    """Quick function to format a subtitle"""
    formatter = SubtitleFormatter()
    formatted = formatter.format(text, start_time, duration, character_name)
    return formatted


def polish_timing(
    lines: List[SubtitleLine],
    min_gap: float = 0.1,
    min_duration: float = 0.5,
) -> List[SubtitleLine]:
    """Polish subtitle timing - ensure gaps and minimum durations

    Args:
        lines: List of subtitle lines
        min_gap: Minimum gap between subtitle end and next start
        min_duration: Minimum duration for any subtitle line

    Returns:
        Polished subtitle lines
    """
    if not lines:
        return lines

    polished = []

    for i, line in enumerate(lines):
        # Ensure minimum duration
        if line.end_time - line.start_time < min_duration:
            line.end_time = line.start_time + min_duration

        # Ensure gap from previous
        if polished and line.start_time - polished[-1].end_time < min_gap:
            # Merge with previous or adjust
            adjustment = min_gap - (line.start_time - polished[-1].end_time)
            line.start_time += adjustment
            line.end_time += adjustment

        # Ensure doesn't overlap with next
        if i < len(lines) - 1:
            next_line = lines[i + 1]
            if line.end_time > next_line.start_time - min_gap:
                overlap = line.end_time - (next_line.start_time - min_gap)
                line.end_time -= overlap / 2
                next_line.start_time += overlap / 2

        polished.append(line)

    return polished


def format_for_srt(lines: List[SubtitleLine]) -> str:
    """Format subtitle lines as SRT text"""
    srt_parts = []
    for i, line in enumerate(lines, 1):
        start_srt = _seconds_to_srt_time(line.start_time)
        end_srt = _seconds_to_srt_time(line.end_time)
        srt_parts.append(f"{i}\n{start_srt} --> {end_srt}\n{line.text}\n")
    return "\n".join(srt_parts)


def _seconds_to_srt_time(seconds: float) -> str:
    """Convert seconds to SRT time format (HH:MM:SS,mmm)"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
