"""Kontrak animasi publik yang tidak bergantung pada Blender."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Keyframe:
    frame: int
    value: Any
    interpolation: str = "BEZIER"

    def validate(self) -> None:
        if self.frame < 1:
            raise ValueError("Frame keyframe harus dimulai dari 1.")
        if self.interpolation not in {"CONSTANT", "LINEAR", "BEZIER"}:
            raise ValueError(f"Interpolasi tidak didukung: {self.interpolation}")


@dataclass(frozen=True)
class Track:
    target: str
    channel: str
    keyframes: tuple[Keyframe, ...]

    def validate(self) -> None:
        if not self.target.strip():
            raise ValueError("Target track tidak boleh kosong.")
        if not self.channel.strip():
            raise ValueError("Channel track tidak boleh kosong.")
        if len(self.keyframes) < 2:
            raise ValueError("Track membutuhkan minimal dua keyframe.")
        frames = [key.frame for key in self.keyframes]
        if frames != sorted(set(frames)):
            raise ValueError("Frame keyframe harus unik dan berurutan.")
        for key in self.keyframes:
            key.validate()


@dataclass(frozen=True)
class AnimationSpec:
    schema_version: str
    name: str
    fps: int
    frame_start: int
    frame_end: int
    tracks: tuple[Track, ...] = field(default_factory=tuple)

    def validate(self) -> None:
        if self.schema_version != "1.0":
            raise ValueError("schema_version yang didukung saat ini adalah 1.0.")
        if not self.name.strip():
            raise ValueError("Nama animasi tidak boleh kosong.")
        if self.fps < 1 or self.fps > 240:
            raise ValueError("FPS harus berada pada rentang 1 sampai 240.")
        if self.frame_start < 1 or self.frame_end < self.frame_start:
            raise ValueError("Rentang frame tidak valid.")
        targets = [(track.target, track.channel) for track in self.tracks]
        if len(targets) != len(set(targets)):
            raise ValueError("Pasangan target dan channel tidak boleh duplikat.")
        for track in self.tracks:
            track.validate()
            if track.keyframes[0].frame < self.frame_start:
                raise ValueError("Keyframe berada sebelum frame awal animasi.")
            if track.keyframes[-1].frame > self.frame_end:
                raise ValueError("Keyframe melewati frame akhir animasi.")
