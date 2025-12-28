# Roadmap

Planned features and improvements for Whisper Dictation.

## Priority: Critical

### 1. Auto-Paste at Cursor Position

**Status:** Not started

**Why Critical:** Industry standard feature (Whisper Flow has this)

**Current:** Text copied to clipboard, requires manual `Ctrl+V`

**Goal:** Automatic paste at exact cursor position

**Implementation:**
- Use win32api for reliable keyboard simulation
- Add configurable delay before paste
- Fallback to notification if paste fails
- Test across 10+ common applications

**Configuration:**
```python
AUTO_PASTE_ENABLED = True
AUTO_PASTE_DELAY = 0.2  # seconds
```

### 2. Sound Alerts

**Status:** Not started

**Why Critical:** Audio feedback improves UX significantly

**Sounds Required:**
- Recording start (short beep)
- Recording stop (different beep)
- Transcription ready (encouraging sound)

**Reason:** Users writing long text don't notice when transcription is ready

### 3. Improved Hebrew Nikud

**Status:** Not started

**Why Critical:** Inconsistent punctuation quality

**Problem:**
- Nikud (vowel marks) sometimes missing
- Inconsistent Hebrew/English mixing

**Potential Solutions:**
- UNIKUD library for nikud addition
- ivrit.ai model (Hebrew-optimized Whisper)
- GPT-4 post-processing

## Priority: Medium

### 4. MP3 Compression

**Status:** Code ready, disabled

**Goal:** Reduce file size by 88% (360KB → 45KB)

**Benefits:**
- Faster uploads
- Quicker response time
- Reduced bandwidth usage

**Requirements:**
- Install pydub
- Install ffmpeg

**Configuration:**
```python
USE_MP3_COMPRESSION = True
MP3_BITRATE = "64k"  # Good for voice
```

**Code Location:** [whisper_engine.py:137-156](../whisper_engine.py#L137-L156)

### 5. Custom Vocabulary

**Status:** Code ready, disabled

**Goal:** Accurate recognition of technical terms

**Examples:**
- "פלאגין" (plugin)
- "KitHub" (proper names)
- Industry-specific terminology

**Method:** Whisper API `initial_prompt` parameter

**Code Location:** [whisper_engine.py:35-44](../whisper_engine.py#L35-L44)

### 6. GPT-4 Punctuation Enhancement

**Status:** Code ready, disabled

**Goal:** Perfect punctuation and formatting

**Cost:** ~$0.0001 per transcription

**Benefits:**
- Proper sentence structure
- Correct comma placement
- Question marks, exclamation points

### 7. Mixed Language Detection

**Status:** Planned

**Problem:** English words in Hebrew speech not recognized well

**Example:**
- Said: "תיקיית improvement"
- Recognized: "תיקיית אימפרובמנט"

**Solution:** Custom vocabulary + context awareness

## Priority: Low

### 8. Rating System UI

**Status:** Database ready, UI not implemented

**Current:**
- `rating` column exists in database
- `update_rating()` functions implemented
- UI missing in history_viewer.py

**Goal:** Add ✓/✗ buttons in History window for user feedback

**Future Use:** Learning and custom word recognition

### 9. Real-time Streaming

**Status:** Research completed

**Goal:** Send audio chunks every 10 seconds during recording

**Benefits:**
- Transcription starts before recording finishes
- Faster perceived response time
- Better UX for long recordings

**Challenge:** Whisper API streaming support

### 10. ivrit.ai Model Integration

**Status:** Research completed

**Goal:** Use Hebrew-optimized Whisper model

**Benefits:**
- Better Hebrew accuracy
- Improved nikud
- Better mixed-language handling

**Consideration:** Cost, API availability

## Implementation Order

Recommended sequence for maximum impact:

1. **Auto-Paste** - Critical for sales
2. **Sound Alerts** - Improved UX
3. **Hebrew Nikud** - Competitive advantage
4. **Enable Ready Features** (MP3, Custom Vocab, GPT-4)
5. **Rating System UI** - Full feedback loop
6. **Real-time Streaming** - Advanced feature

## Disabled Features

Features currently implemented but disabled due to stability concerns:

### MP3 Compression
- **Why disabled:** Required additional dependencies
- **Enable when:** After testing with ffmpeg

### Custom Vocabulary
- **Why disabled:** Needs vocabulary list refinement
- **Enable when:** After creating comprehensive word list

### GPT-4 Punctuation
- **Why disabled:** Additional API cost
- **Enable when:** After user testing and cost analysis

All code exists and can be enabled via `config.py` flags.

## Version Planning

### v2.1 - UX Improvements
- Auto-paste implementation
- Sound alerts
- UI polish

### v2.2 - Hebrew Enhancements
- Nikud improvements
- Mixed language handling
- Custom vocabulary

### v2.3 - Performance
- MP3 compression enabled
- Optimized API calls
- Caching improvements

### v3.0 - Advanced Features
- Real-time streaming
- Rating system UI
- ivrit.ai integration
- GPT-4 post-processing

## Contributing

Want to implement a feature? See [CONTRIBUTING.md](../CONTRIBUTING.md) for guidelines.

Priorities may shift based on:
- User feedback
- Market demands
- Technical feasibility
- API availability
