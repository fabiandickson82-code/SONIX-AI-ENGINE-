# SONIX AI Engine — Project Plan

## 1. Vision

Build SONIX as a usable AI music-generation engine that accepts natural-language song instructions and produces playable audio. The first release will prioritize reliable text-to-music generation through ACE-Step 1.5.

## 2. Scope of the first version (MVP)

### User-facing features
- Enter a song description / music prompt.
- Optionally provide lyrics.
- Select genre, mood, language, and vocal or instrumental output.
- Choose a supported duration.
- Submit a generation job and see its status.
- Play and download completed audio.

### Backend features
- Validate requests and reject unsupported inputs.
- Create and track generation jobs.
- Call the ACE-Step 1.5 API.
- Handle timeouts, failures, and retries safely.
- Store generated audio and job metadata.
- Return a stable playback/download URL.

### Out of scope for the first milestone
- Training a new foundation music model.
- Public multi-user billing and subscriptions.
- Mobile app-store release.
- Advanced audio editing and stem separation.

## 3. Planned architecture

1. **Frontend:** SONIX web interface.
2. **Backend:** API for authentication (if needed), request validation, job orchestration, and results.
3. **Inference server:** ACE-Step 1.5 running on a cloud GPU.
4. **Storage:** Audio files and metadata storage.
5. **Database:** Job state, timestamps, parameters, and output references.
6. **GitHub:** Source code, documentation, issue tracking, and automated tests.

The backend must communicate with the inference server over a protected endpoint. Secrets must stay server-side.

## 4. Milestones and acceptance tests

### Phase 0 — Repository and project foundation
- [x] Create SONIX repository.
- [x] Add project overview.
- [x] Add this implementation plan.
- [ ] Agree on initial app/backend technology.
- [ ] Add contribution and environment setup instructions.

**PASS:** Repository contains the project overview and a versioned plan.

### Phase 1 — ACE-Step 1.5 deployment
- [ ] Select a compatible cloud GPU.
- [ ] Deploy ACE-Step 1.5 and download required model files.
- [ ] Start the official inference/API service.
- [ ] Configure secure access and health checks.
- [ ] Run one test generation and retrieve the audio file.

**PASS:** A real prompt sent to the deployed API produces a playable audio file.  
**FAIL:** Server unavailable, model fails to load, API errors, or no valid audio is returned.

### Phase 2 — SONIX backend
- [ ] Create backend project and configuration.
- [ ] Add a health endpoint.
- [ ] Add a generation-job endpoint.
- [ ] Validate prompt and generation parameters.
- [ ] Connect backend to ACE-Step API using server-side secrets.
- [ ] Track queued, running, completed, and failed jobs.

**PASS:** Backend can submit a job, track it, and return the generated audio reference.

### Phase 3 — Audio storage
- [ ] Choose object/file storage.
- [ ] Save generated audio with unique identifiers.
- [ ] Save generation metadata and job status.
- [ ] Return a protected or appropriately shareable audio URL.

**PASS:** Generated audio remains available after the inference job ends and can be retrieved.

### Phase 4 — SONIX interface
- [ ] Build prompt and optional lyrics inputs.
- [ ] Add genre, mood, language, and output-type controls.
- [ ] Add generation progress/status.
- [ ] Add audio playback and download.
- [ ] Show clear errors and retry guidance.

**PASS:** A user can submit a prompt in the interface and play/download the resulting audio.

### Phase 5 — Reliability and security
- [ ] Add request limits and input validation.
- [ ] Keep secrets out of source control.
- [ ] Add timeout and retry policies.
- [ ] Add automated backend tests.
- [ ] Test failed jobs and server restarts.
- [ ] Document deployment and shutdown steps to control GPU costs.

**PASS:** Core flows and failure cases pass tests without exposing secrets.

### Phase 6 — Release candidate
- [ ] Deploy frontend and backend.
- [ ] Connect production inference endpoint.
- [ ] Run end-to-end generation tests.
- [ ] Document known limitations.
- [ ] Tag the first release.

**PASS:** A complete user journey works from prompt submission to audio playback/download.

## 5. Working method

- Complete one phase at a time.
- For every step, record the expected result and a PASS/FAIL test.
- Do not mark a step complete until its test passes.
- Keep deployment credentials and API keys in secure environment settings, never in committed files.
- Stop the GPU instance when it is not needed.

## 6. Current status

Only repository setup and planning documents are in place. No backend, frontend, model server, GPU deployment, or audio generation integration has been implemented yet.

## 7. Immediate next step

Choose the backend and frontend stack, then create the minimal project skeleton and a health-check test before deploying the model.
