# Complete System Workflow

Visual guide to how the face detection and recognition system works from end to end.

## System Workflow Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     USER INTERACTION                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
              ┌───────────────────────────────┐
              │   Choose Operation Mode       │
              └───────┬───────────┬───────────┘
                      │           │
        ┌─────────────┼───────────┼─────────────┐
        │             │           │             │
        ▼             ▼           ▼             ▼
  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
  │  DETECT  │  │ REGISTER │  │RECOGNIZE │  │  CAPTURE │
  │   MODE   │  │   MODE   │  │   MODE   │  │  SAMPLES │
  └──────────┘  └──────────┘  └──────────┘  └──────────┘
```

## Mode 1: Face Detection Workflow

**Purpose**: Detect faces in real-time without recognition

```
START
  │
  ▼
┌────────────────────────┐
│  Initialize Detector   │
│  - Load MTCNN/HOG/CNN  │
│  - Set confidence=0.5  │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│   Initialize Camera    │
│   - Open webcam (idx=0)│
│   - Set 640x480 @ 30fps│
└───────────┬────────────┘
            │
            ▼
        ┌───────┐
        │ LOOP  │◄──────────────┐
        └───┬───┘               │
            │                   │
            ▼                   │
┌────────────────────────┐      │
│   Capture Frame        │      │
│   - Read from camera   │      │
│   - BGR format         │      │
└───────────┬────────────┘      │
            │                   │
            ▼                   │
┌────────────────────────┐      │
│   Frame Skipping?      │      │
│   - Every Nth frame    │      │
│   - N = SKIP_FRAMES    │      │
└───────────┬────────────┘      │
            │                   │
        ┌───┴───┐               │
        │ Skip? │ YES ──────────┤
        └───┬───┘               │
            │ NO                │
            ▼                   │
┌────────────────────────┐      │
│ Convert BGR → RGB      │      │
└───────────┬────────────┘      │
            │                   │
            ▼                   │
┌────────────────────────┐      │
│   Detect Faces         │      │
│   - Run pre-trained    │      │
│   - Get bounding boxes │      │
│   - Get confidence     │      │
└───────────┬────────────┘      │
            │                   │
            ▼                   │
┌────────────────────────┐      │
│ Filter by Confidence   │      │
│ - Keep if > threshold  │      │
└───────────┬────────────┘      │
            │                   │
            ▼                   │
┌────────────────────────┐      │
│   Draw Boxes & Labels  │      │
│   - Green rectangles   │      │
│   - Confidence text    │      │
└───────────┬────────────┘      │
            │                   │
            ▼                   │
┌────────────────────────┐      │
│   Update FPS Counter   │      │
└───────────┬────────────┘      │
            │                   │
            ▼                   │
┌────────────────────────┐      │
│   Display Frame        │      │
│   - cv2.imshow()       │      │
│   - Show FPS           │      │
└───────────┬────────────┘      │
            │                   │
            ▼                   │
        ┌───────┐               │
        │ 'q'?  │ NO ───────────┘
        └───┬───┘
            │ YES
            ▼
┌────────────────────────┐
│  Cleanup & Exit        │
│  - Release camera      │
│  - Close windows       │
└────────────────────────┘
  │
  ▼
END
```

## Mode 2: Registration Workflow

**Purpose**: Register a new person with 1-5 images

```
START
  │
  ▼
┌────────────────────────────────┐
│  User Provides:                │
│  - Name: "John Doe"            │
│  - Images: 3-5 photos          │
└───────────┬────────────────────┘
            │
            ▼
┌────────────────────────────────┐
│  Initialize Recognizer         │
│  - Load FaceNet model          │
│  - Model pre-trained on 3.3M   │
└───────────┬────────────────────┘
            │
            ▼
┌────────────────────────────────┐
│  For Each Image:               │
└───────────┬────────────────────┘
            │
            ▼
        ┌───────┐
        │ LOOP  │◄──────────────────┐
        └───┬───┘                   │
            │                       │
            ▼                       │
┌────────────────────────────────┐ │
│  Detect Face in Image          │ │
│  - Use detector.detect_faces() │ │
└───────────┬────────────────────┘ │
            │                       │
        ┌───┴───┐                  │
        │Found? │ NO → Skip image  │
        └───┬───┘                   │
            │ YES                   │
            ▼                       │
┌────────────────────────────────┐ │
│  Extract Face Region           │ │
│  - Crop using bounding box     │ │
│  - Add margin                  │ │
└───────────┬────────────────────┘ │
            │                       │
            ▼                       │
┌────────────────────────────────┐ │
│  Preprocess Face               │ │
│  - Resize to 160x160           │ │
│  - Convert BGR → RGB           │ │
│  - Normalize: (x-127.5)/128    │ │
└───────────┬────────────────────┘ │
            │                       │
            ▼                       │
┌────────────────────────────────┐ │
│  Generate Embedding            │ │
│  - FaceNet forward pass        │ │
│  - Output: 512-dim vector      │ │
│  - L2 normalized               │ │
└───────────┬────────────────────┘ │
            │                       │
            ▼                       │
┌────────────────────────────────┐ │
│  Store Embedding               │ │
│  - Add to list                 │ │
└───────────┬────────────────────┘ │
            │                       │
        ┌───┴───┐                  │
        │ More? │ YES ──────────────┘
        └───┬───┘
            │ NO
            ▼
┌────────────────────────────────┐
│  Average All Embeddings        │
│  - Mean of 3-5 vectors         │
│  - More robust representation  │
└───────────┬────────────────────┘
            │
            ▼
┌────────────────────────────────┐
│  Save to Database              │
│  - Name: "John Doe"            │
│  - Embedding: avg_vector       │
│  - Format: pickle              │
│  - Path: data/embeddings/      │
└───────────┬────────────────────┘
            │
            ▼
┌────────────────────────────────┐
│  Confirm Success               │
│  "Registered John Doe with     │
│   3 images"                    │
└────────────────────────────────┘
  │
  ▼
END
```

## Mode 3: Recognition Workflow

**Purpose**: Detect and recognize faces in real-time

```
START
  │
  ▼
┌────────────────────────────────┐
│  Initialize Components         │
│  - Detector (MTCNN)            │
│  - Recognizer (FaceNet)        │
│  - Camera                      │
└───────────┬────────────────────┘
            │
            ▼
┌────────────────────────────────┐
│  Load Known Embeddings         │
│  - From: data/embeddings/      │
│  - Names: [John, Jane, ...]    │
│  - Vectors: 512-dim each       │
└───────────┬────────────────────┘
            │
            ▼
        ┌───────┐
        │ LOOP  │◄───────────────────┐
        └───┬───┘                    │
            │                        │
            ▼                        │
┌────────────────────────────────┐  │
│  Capture Frame                 │  │
└───────────┬────────────────────┘  │
            │                        │
            ▼                        │
┌────────────────────────────────┐  │
│  Detect Faces                  │  │
│  - Multiple faces possible     │  │
└───────────┬────────────────────┘  │
            │                        │
        ┌───┴───┐                   │
        │ Any?  │ NO → Display ─────┤
        └───┬───┘                    │
            │ YES                    │
            ▼                        │
    ┌───────────────┐                │
    │  For Each     │◄──────────┐   │
    │  Detected     │           │   │
    │  Face         │           │   │
    └───┬───────────┘           │   │
        │                       │   │
        ▼                       │   │
┌────────────────────────────────┐ │   │
│  Extract Face Region           │ │   │
│  - Crop using box (x,y,w,h)    │ │   │
└───────────┬────────────────────┘ │   │
            │                       │   │
            ▼                       │   │
┌────────────────────────────────┐ │   │
│  Generate Embedding            │ │   │
│  - Preprocess (160x160)        │ │   │
│  - FaceNet inference           │ │   │
│  - Output: 512-dim vector      │ │   │
└───────────┬────────────────────┘ │   │
            │                       │   │
            ▼                       │   │
┌────────────────────────────────┐ │   │
│  Compare with Known Faces      │ │   │
│  - Cosine similarity           │ │   │
│  - For each known embedding    │ │   │
└───────────┬────────────────────┘ │   │
            │                       │   │
            ▼                       │   │
┌────────────────────────────────┐ │   │
│  Similarity Calculation        │ │   │
│  sim = (A·B)/(||A||×||B||)     │ │   │
│  Result: 0.0 to 1.0            │ │   │
└───────────┬────────────────────┘ │   │
            │                       │   │
            ▼                       │   │
┌────────────────────────────────┐ │   │
│  Find Best Match               │ │   │
│  - Highest similarity          │ │   │
│  - Get corresponding name      │ │   │
└───────────┬────────────────────┘ │   │
            │                       │   │
            ▼                       │   │
    ┌───────────────┐              │   │
    │ Similarity >  │              │   │
    │  Threshold?   │              │   │
    │   (0.6)       │              │   │
    └───┬───────┬───┘              │   │
        │       │                   │   │
       YES     NO                   │   │
        │       │                   │   │
        ▼       ▼                   │   │
    ┌─────┐  ┌─────────┐           │   │
    │Name │  │"Unknown"│           │   │
    └──┬──┘  └────┬────┘           │   │
       │          │                 │   │
       └────┬─────┘                 │   │
            │                       │   │
            ▼                       │   │
┌────────────────────────────────┐ │   │
│  Draw Results                  │ │   │
│  - Green box if known          │ │   │
│  - Red box if unknown          │ │   │
│  - Name + confidence label     │ │   │
└───────────┬────────────────────┘ │   │
            │                       │   │
        ┌───┴───┐                  │   │
        │ More  │ YES ──────────────┘   │
        │ Faces?│                       │
        └───┬───┘                       │
            │ NO                        │
            ▼                           │
┌────────────────────────────────┐     │
│  Display Frame                 │     │
│  - All faces labeled           │     │
│  - Show FPS                    │     │
└───────────┬────────────────────┘     │
            │                           │
        ┌───┴───┐                      │
        │ 'q'?  │ NO ───────────────────┘
        └───┬───┘
            │ YES
            ▼
┌────────────────────────────────┐
│  Cleanup & Exit                │
└────────────────────────────────┘
  │
  ▼
END
```

## Mode 4: Sample Capture Workflow

**Purpose**: Capture face samples from webcam for registration

```
START
  │
  ▼
┌────────────────────────────────┐
│  User Input:                   │
│  - Name: "Jane Smith"          │
│  - Num samples: 5              │
└───────────┬────────────────────┘
            │
            ▼
┌────────────────────────────────┐
│  Initialize Components         │
│  - Detector (MTCNN)            │
│  - Camera                      │
│  - Counter: 0/5                │
└───────────┬────────────────────┘
            │
            ▼
        ┌───────┐
        │ LOOP  │◄───────────────────┐
        └───┬───┘                    │
            │                        │
            ▼                        │
┌────────────────────────────────┐  │
│  Capture Frame                 │  │
└───────────┬────────────────────┘  │
            │                        │
            ▼                        │
┌────────────────────────────────┐  │
│  Detect Face                   │  │
│  - High confidence (>0.9)      │  │
└───────────┬────────────────────┘  │
            │                        │
        ┌───┴───┐                   │
        │Found? │                    │
        └───┬───┘                    │
            │                        │
       ┌────┴────┐                  │
       │         │                   │
      YES       NO                   │
       │         │                   │
       ▼         ▼                   │
  ┌────────┐  ┌──────────┐          │
  │ Green  │  │   Red    │          │
  │  Box   │  │  Warning │          │
  └───┬────┘  └────┬─────┘          │
      │            │                 │
      └─────┬──────┘                 │
            │                        │
            ▼                        │
┌────────────────────────────────┐  │
│  Display Instructions          │  │
│  "Press SPACE to capture"      │  │
│  "Captured: 3/5"               │  │
└───────────┬────────────────────┘  │
            │                        │
            ▼                        │
    ┌───────────────┐               │
    │  Key Press?   │               │
    └───┬───────────┘               │
        │                            │
   ┌────┴────┐                      │
   │         │                       │
  SPACE     'q'                     │
   │         │                       │
   ▼         ▼                       │
┌──────┐  ┌──────┐                  │
│Save? │  │ Exit │                  │
└──┬───┘  └──────┘                  │
   │                                 │
  ┌┴─────────┐                      │
  │ Good     │                       │
  │ Face?    │                       │
  └┬─────────┘                      │
   │                                 │
  YES                                │
   │                                 │
   ▼                                 │
┌────────────────────────────────┐  │
│  Extract Face with Margin      │  │
│  - 20% margin around box       │  │
└───────────┬────────────────────┘  │
            │                        │
            ▼                        │
┌────────────────────────────────┐  │
│  Save Image                    │  │
│  - jane_smith_1.jpg            │  │
│  - To: known_faces/jane_smith/ │  │
└───────────┬────────────────────┘  │
            │                        │
            ▼                        │
┌────────────────────────────────┐  │
│  Increment Counter             │  │
│  - 3/5 → 4/5                   │  │
└───────────┬────────────────────┘  │
            │                        │
        ┌───┴───┐                   │
        │ Done? │ NO ────────────────┘
        │ (5/5) │
        └───┬───┘
            │ YES
            ▼
┌────────────────────────────────┐
│  Success Message               │
│  "Captured 5 samples"          │
│  "Next: python main.py         │
│   --mode register ..."         │
└────────────────────────────────┘
  │
  ▼
END
```

## Data Flow Summary

### Detection Only
```
Camera → Frame → Detector → Boxes → Display
```

### Registration
```
Images → Detector → Face Regions → Recognizer → Embeddings → Average → Save
```

### Recognition
```
Camera → Frame → Detector → Faces → Recognizer → Embeddings →
Compare → Similarity → Match → Name → Display
```

## Performance Characteristics

### Frame Processing Times (Typical)

```
Detection (MTCNN):      30-50ms  → ~20-30 FPS
Recognition (FaceNet):  50-100ms → ~10-20 FPS
Total (both):          80-150ms → ~7-12 FPS

With Frame Skipping (SKIP_FRAMES=2):
Effective FPS: 15-25 FPS (smooth real-time)

With GPU:
Detection:   10-20ms  → ~50-100 FPS
Recognition: 20-40ms  → ~25-50 FPS
Total:      30-60ms  → ~15-30 FPS
```

### Memory Usage

```
Initial Load:
- Models loaded:     ~500MB
- OpenCV:           ~100MB
Total:              ~600MB

During Operation:
- Frame buffer:      ~5MB
- Embeddings cache:  ~1-10MB (depends on # of people)
- Processing:       ~50MB
Peak:               ~700MB
```

## Error Handling Flow

```
Operation Attempt
      │
      ▼
  ┌───────┐
  │Success│─────→ Continue
  └───┬───┘
      │ Failure
      ▼
┌─────────────┐
│ Error Type? │
└─────┬───────┘
      │
  ┌───┴────────┬──────────┬─────────┐
  │            │          │         │
  ▼            ▼          ▼         ▼
Camera     Detection  Recognition File
Error        Error      Error     Error
  │            │          │         │
  ▼            ▼          ▼         ▼
Retry    Use Empty  Return     Create
Once        List    "Unknown"   Directory
  │            │          │         │
  └────────────┴──────────┴─────────┘
               │
               ▼
        Log Error + Continue
               │
               ▼
          User Feedback
```

---

This workflow guide shows the complete system operation from user input to final output. Each mode has specific responsibilities and clear data flow paths.
