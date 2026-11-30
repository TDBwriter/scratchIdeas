# 01 — Audio pipeline

## Purpose
Turn the live microphone into contiguous `AudioChunk`s, a transcript, and labels — the inputs to the secure log (02) and the messaging frame parser (03).

## Data
Consumes: the microphone. Produces: `AudioChunk`, `TranscriptSegment[]`, `Label[]` (see 00).

## Interface
```python
class AudioSource(Protocol):
    def frames(self) -> Iterator[bytes]: ...   # 16-bit mono PCM frames at sample_rate

class Chunker:
    def __init__(self, sample_rate: int, chunk_seconds: int): ...
    def push(self, frame: bytes) -> Optional[AudioChunk]: ...   # emits when a chunk fills

class Transcriber(Protocol):
    def transcribe(self, chunk: AudioChunk) -> list[TranscriptSegment]: ...

class Labeler(Protocol):
    def label(self, segments: list[TranscriptSegment]) -> list[Label]: ...
```
Reference implementations: `SoundDeviceSource` (sounddevice), `FileSource` (WAV, for tests), `FasterWhisperTranscriber` (faster-whisper), `SpacyRuleLabeler` (spaCy + regex).

## Behavior
- Capture MUST be 16 kHz mono 16-bit PCM; resample if the device differs.
- Chunks MUST be contiguous: `chunk[n].end_time == chunk[n+1].start_time`, `seq` monotonic from 0, no gaps or overlaps.
- The pipeline MUST NOT drop audio under transcription backpressure: chunks queue for the log even if STT lags. STT MAY run behind real time; the log is the source of truth.
- Transcriber SHOULD use the GPU when available, else CPU.
- Labeler MUST tag at least PERSON, LOCATION, TIME, CALLSIGN, PROWORD_FRAME; VEHICLE and PLATE SHOULD be tagged by rule. Labels carry char offsets into the segment text.
- PROWORD_FRAME labels mark where the frame grammar matched, feeding 03.

## Acceptance tests
- A 30 s recording yields contiguous chunks covering `[0, 30)` with no gaps or overlaps.
- The transcript of a known clip has WER at or below a recorded baseline for the chosen model.
- The labeler tags the callsign and "over"/"out" in a scripted utterance; precision/recall measured against a labeled fixture.
- Under induced STT lag (a sleep in the transcriber), no `AudioChunk` is lost from the log.

## Deferred
Diarization (speaker), VAD silence-trimming, multi-mic/beamforming, the whisper/normal/shout classifier (Phase 1 stealth).

## Resolved (spec review — see decisions.md)
- **Chunk length = 2 s** (D1): the single unit for capture, log and transcription. VAD/streaming on the messaging path is the Phase 1 lever if the latency goal is missed.
