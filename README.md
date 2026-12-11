# SONIX AI Engine

SONIX is an AI-powered music generation platform. The goal is to let a user describe a song, optionally provide lyrics and musical preferences, generate real audio, then listen to and download the result.

## Project status

**Stage:** Planning and repository setup  
**Current implementation:** Not started  
**Target generation model:** ACE-Step 1.5  
**Planned inference host:** Cloud GPU (for example, RunPod)  
**Source control:** GitHub

## How the system will work

1. The SONIX user interface collects a music prompt, lyrics (optional), genre, mood, language, vocals/instrumental choice, and duration.
2. The SONIX backend validates the request and sends it to the ACE-Step 1.5 inference API.
3. The GPU server runs the model and generates the audio.
4. The backend receives the result, stores the audio and metadata, and returns a job status and playback URL.
5. The interface lets the user monitor generation, play the track, and download it.

## Planned architecture

```text
User
  |
  v
SONIX Web / App UI
  |
  v
SONIX Backend API ---- Database / Job Status
  |
  v
ACE-Step 1.5 API
  |
  v
Cloud GPU Inference Server
  |
  v
Generated Audio -> Object Storage -> Playback / Download
```

GitHub stores the source code and project documentation. It does not itself provide the GPU needed to generate music.

## Main principles

- Build in small, testable stages.
- Keep model inference separate from the user-facing backend.
- Never expose API keys or server secrets in frontend code or GitHub.
- Use environment variables for configuration.
- Verify each stage with explicit PASS/FAIL tests before moving forward.
- Track generation jobs so long-running audio tasks do not block normal API requests.

## Project documents

- [Project plan and milestones](docs/PROJECT_PLAN.md)

## Important

ACE-Step 1.5 is the planned generation engine, not yet deployed or connected. No music generation is available until the model server, backend integration, and tests are completed.
