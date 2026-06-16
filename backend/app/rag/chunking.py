import re
from typing import List, Dict, Optional
from dataclasses import dataclass, field


SECTION_PATTERNS = [
    (r"(?i)^(?:education|academic|academic background|studies)\b", "education"),
    (r"(?i)^(?:experience|work experience|professional experience|employment|work history)\b", "experience"),
    (r"(?i)^(?:skills|technical skills|core competencies|expertise|technologies)\b", "skills"),
    (r"(?i)^(?:projects|personal projects|key projects|side projects)\b", "projects"),
    (r"(?i)^(?:certifications|certificates|licenses)\b", "certifications"),
    (r"(?i)^(?:education|summary|profile|about me|professional summary|objective)\b", "summary"),
    (r"(?i)^(?:languages|language)\b", "languages"),
    (r"(?i)^(?:publications|papers|research)\b", "publications"),
    (r"(?i)^(?:awards|honors|achievements)\b", "awards"),
    (r"(?i)^(?:interests|volunteering|volunteer|activities|extracurricular)\b", "interests"),
]


@dataclass
class Chunk:
    content: str
    section_type: Optional[str]
    chunk_index: int
    metadata: Dict = field(default_factory=dict)


def detect_section(line: str) -> Optional[str]:
    stripped = line.strip().rstrip(":")
    for pattern, section_type in SECTION_PATTERNS:
        if re.match(pattern, stripped):
            return section_type
    return None


def split_into_sections(text: str) -> List[Dict[str, str]]:
    lines = text.split("\n")
    sections: List[Dict[str, str]] = []
    current_section: Optional[str] = None
    current_lines: List[str] = []

    for line in lines:
        detected = detect_section(line)
        if detected:
            if current_lines:
                sections.append({
                    "type": current_section or "unknown",
                    "content": "\n".join(current_lines).strip(),
                })
                current_lines = []
            current_section = detected
        elif current_section is None and line.strip():
            current_section = "summary"
            current_lines.append(line)
        elif line.strip():
            current_lines.append(line)
        elif not line.strip() and current_section:
            if current_lines:
                sections.append({
                    "type": current_section,
                    "content": "\n".join(current_lines).strip(),
                })
                current_lines = []

    if current_lines:
        sections.append({
            "type": current_section or "unknown",
            "content": "\n".join(current_lines).strip(),
        })

    return sections


def chunk_section(
    content: str,
    section_type: str,
    chunk_index_start: int,
    chunk_size: int = 800,
    chunk_overlap: int = 160,
) -> List[Chunk]:
    if len(content) <= chunk_size:
        return [
            Chunk(
                content=content,
                section_type=section_type,
                chunk_index=chunk_index_start,
            )
        ]

    chunks: List[Chunk] = []
    start = 0
    idx = chunk_index_start

    while start < len(content):
        end = min(start + chunk_size, len(content))

        if end < len(content):
            break_point = content.rfind("\n", start, end)
            if break_point > start + chunk_size // 2:
                end = break_point
            else:
                break_point = content.rfind(". ", start, end)
                if break_point > start + chunk_size // 2:
                    end = break_point + 1

        chunks.append(
            Chunk(
                content=content[start:end].strip(),
                section_type=section_type,
                chunk_index=idx,
            )
        )
        idx += 1
        start = end - chunk_overlap if end < len(content) else len(content)

    return chunks


def chunk_resume(
    text: str,
    chunk_size: int = 800,
    chunk_overlap: int = 160,
) -> List[Chunk]:
    sections = split_into_sections(text)
    all_chunks: List[Chunk] = []
    global_idx = 0

    for section in sections:
        section_chunks = chunk_section(
            content=section["content"],
            section_type=section["type"],
            chunk_index_start=global_idx,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
        for c in section_chunks:
            c.metadata["section"] = section["type"]
            c.metadata["word_count"] = len(c.content.split())
            c.metadata["char_count"] = len(c.content)
        all_chunks.extend(section_chunks)
        global_idx += len(section_chunks)

    return all_chunks


def format_chunks_for_llm(chunks: List[Chunk]) -> str:
    parts = []
    for chunk in chunks:
        label = f"[{chunk.section_type.upper()}]" if chunk.section_type else ""
        parts.append(f"{label} {chunk.content}")
    return "\n\n".join(parts)
