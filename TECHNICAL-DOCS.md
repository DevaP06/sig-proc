# ECGenius: Signal Processing Pipeline — Technical Documentation

> **Purpose:** End-to-end documentation of the algorithms and methodology used to digitize paper ECG records. Intended as the primary reference for preparing presentation slides.

---

## Pipeline Overview

```
Raw ECG Scan
     │
     ▼
[1] Image Pre-processing
     │  • White-point normalization
     │  • Rotation correction (Hough Transform)
     │  • User-defined ROI cropping per lead
     ▼
[2] Grid Detection & Calibration
     │  • All-dark-pixel binarization
     │  • Column/row density profiling
     │  • Autocorrelation → grid period (pixels)
     │  • Sub-pixel refinement (quadratic interpolation)
     ▼
[3] Signal Detection (Adaptive Binarization)
     │  • Custom Otsu threshold (hill-climbing)
     │  • Adaptive hedging loop
     │  • Grid-detectability guard
     ▼
[4] Signal Extraction (Dynamic Programming / Viterbi)
     │  • Column-wise candidate point detection
     │  • DP path scoring (distance + angle continuity)
     │  • Backtracking & gap interpolation
     ▼
[5] Physical Unit Calibration
     │  • Pixel → mm → mV  (voltage axis)
     │  • Pixel → mm → sec (time axis)
     │  • Baseline zeroing (mode subtraction)
     │  • Temporal alignment (lead start-time padding)
     ▼
[6] Export
     CSV / Tab / Space delimited numerical signal
```

---

## Stage 1 — Image Pre-processing

### 1.1 Image Loading & Representation

The input image (PNG, JPG, TIFF) is loaded via OpenCV as a 3-channel BGR `ColorImage`. Three image types are used throughout the pipeline:

| Type | Shape | Values | Purpose |
|---|---|---|---|
| `ColorImage` | (H, W, 3) uint8 | 0–255 per channel | Input, visualization |
| `GrayscaleImage` | (H, W) uint8 | 0–255 | Intermediate processing |
| `BinaryImage` | (H, W) uint8 | 0 or 1 | Masks for grid/signal |

**Color → Grayscale conversion** uses the luminosity formula (ITU-R BT.601):
```
gray = 0.299·R + 0.587·G + 0.114·B
```

### 1.2 White-Point Normalization

Paper ECGs vary in background brightness. To normalize for this, the grayscale image is histogram-shifted so that the most common pixel value (the paper background) maps to pure white (255):

```python
white_point   = argmax(histogram(gray_image))
scale_factor  = 255 / white_point
adjusted      = gray_image * scale_factor
```

This ensures consistent binarization thresholds across different paper qualities and scanner settings.

### 1.3 Rotation Correction

Scanned ECGs are frequently tilted. Rotation is estimated via **Probabilistic Hough Line Transform**:

1. The image is binarized to isolate all dark pixels.
2. `cv2.HoughLines` detects dominant line orientations.
3. Each line's angle is taken modulo 90° to get its tilt offset.
4. Candidates with absolute offset < 30° are averaged to estimate the skew angle.
5. `cv2.warpAffine` with cubic interpolation rotates the full image to correct the tilt.

```python
angle_offsets = [theta % 90 for (rho, theta) in hough_lines]
estimated_angle = mean([a for a in angle_offsets if abs(a) < 30])
corrected = cv2.warpAffine(image, rotation_matrix, ..., flags=INTER_CUBIC)
```

**Border fill:** white (255, 255, 255) — matches paper background.

### 1.4 ROI Cropping

The user draws a bounding box (Region of Interest) around each ECG lead independently. Each crop is stored as `Rectangle(x, y, width, height)` and is applied after rotation, producing one independent `ColorImage` per lead.

---

## Stage 2 — Grid Detection & Calibration

The ECG grid provides the spatial ruler that converts pixel distances to physical units. The grid period (spacing between grid lines) must be estimated automatically.

### 2.1 Grid Binarization

To isolate the grid from other content, all pixels below a fixed brightness threshold (230/255) are turned on:

```python
adjusted = gray.whitePointAdjusted()
binary   = adjusted.toBinary(threshold=230)   # 1 = dark pixel, 0 = background
```

No morphological operations at this stage — both signal and grid lines are captured.

### 2.2 Column & Row Density Profiles

The binary grid image is projected onto its axes by summing pixel values:

```
column_density[x] = Σ_y  binary[y, x]   (vertical projection)
row_density[y]    = Σ_x  binary[y, x]   (horizontal projection)
```

These 1-D profiles are periodic whenever the grid is present: peaks appear every *grid_period* pixels.

### 2.3 Autocorrelation for Period Estimation

The grid period is found by computing the **normalized autocorrelation** of each density profile:

```
R(τ) = corr( density[0 : N-τ],  density[τ : N] )
```

The first significant peak of R(τ) at lag τ > 0 corresponds directly to the grid spacing in pixels.

**Implementation** (`common.autocorrelation`):
```python
def autocorrelation(signal):
    return [corrcoef(signal[:-τ], signal[τ:])[0,1]  for τ in range(len(signal)//2)]
```

Peak detection uses `scipy.signal.find_peaks` with:
- `height ≥ 0.3`  (minimum correlation strength)
- `prominence ≥ 0.05` (to reject noise)

### 2.4 Sub-Pixel Refinement (Quadratic Interpolation)

The discrete autocorrelation only resolves peaks at integer lags. To obtain sub-pixel accuracy, a **quadratic (Lagrange) interpolant** is fitted around the detected peak index ± 2 samples, then the continuous maximum is found:

```python
f    = interp1d(range(peak-2, peak+3), R[peak-2:peak+3], kind='quadratic')
newX = arange(peak-2, peak+2, step=0.01)
grid_period = newX[ argmax(f(newX)) ]   # sub-pixel resolution
```

Both column and row periods are computed; column period is preferred (more reliable for standard ECG paper orientation).

---

## Stage 3 — Signal Detection (Adaptive Binarization)

The goal here is a binary image where **only the ECG trace pixels are 1** and everything else (grid lines, background) is 0.

### 3.1 Custom Otsu Threshold

Otsu's method finds the optimal global threshold k* that maximises **between-class variance** σ²_B:

```
σ²_B(k) = (μ_T · ω(k) − μ(k))²  /  [ω(k) · (1 − ω(k))]
```

Where:
- ω(k) = cumulative pixel probability up to k
- μ(k) = cumulative mean up to k
- μ_T  = total mean of the image

The optimal k* is located via **1-D hill-climbing** starting from the mid-grey level:

```python
def climb1dHill(xs, evaluate):
    current = xs[len(xs) // 2]
    while True:
        if evaluate(current - 1) > evaluate(current): current -= 1; continue
        if evaluate(current + 1) > evaluate(current): current += 1; continue
        return current   # local maximum found
```

This custom implementation (rather than OpenCV's built-in) is used for full algorithmic control.

### 3.2 Adaptive Hedging Loop

A single Otsu threshold is too aggressive — it retains grid lines together with the signal. The **adaptive hedging** strategy iteratively lowers the threshold until the grid periodicity is no longer detectable:

```python
hedging = 1.0          # start at full Otsu threshold
min_hedge = 0.6

while _gridIsDetectable(binary):
    hedging -= 0.05
    if hedging < min_hedge: break
    binary = gray.toBinary(otsu_threshold * hedging)
```

### 3.3 Grid-Detectability Guard

At each step, grid detectability is assessed by running autocorrelation on the candidate binary image:

```python
def _gridIsDetectable(binary):
    col_density = sum(binary, axis=0)
    R = autocorrelation(col_density)
    return _estimateFirstPeakLocation(R) is not None
```

If a significant autocorrelation peak is still found → the threshold is still too permissive (grid lines are present) → keep lowering. Once no peak is found, the grid has been sufficiently suppressed and only the trace remains.

**Key insight:** The hedging uses the grid's periodicity as a feedback signal to self-tune the binarization threshold.

---

## Stage 4 — Signal Extraction (Viterbi Dynamic Programming)

The binary signal image contains the ECG trace as a set of lit pixels. The task is to convert this 2-D point cloud into a 1-D time series: one y-value (row) per x-value (column).

### 4.1 Candidate Point Detection

The binary image is scanned **column by column**. Within each column, contiguous runs of "on" pixels are found and their **centres** are treated as candidate signal points:

```
Column x:   |..####..#....| 
               → runs: (2,5), (8,8)
               → centers: [3, 8]
               → candidate Points: [(x=col, y=3), (x=col, y=8)]
```

### 4.2 Viterbi-Style Dynamic Programming

For each candidate point p, the algorithm finds the **best predecessor** in the previous columns by minimizing a composite score:

```
score(current, candidate) =
    distance_weight   × euclidean_distance(current, candidate)
  + (1 − distance_weight) × angle_dissimilarity(current, candidate)
```

Where:
- `euclidean_distance(p1, p2) = √((x1-x2)² + (y1-y2)²)`
- `angle_dissimilarity(θ1, θ2) = 1 − (180 − |θ2 − θ1|) / 180`
  (penalises sharp direction changes)
- `DISTANCE_WEIGHT = 0.5` (equal weighting)

The DP recurrence:
```
best_score[p] = min over all adjacent q:  (best_score[q] + score(p, q))
best_prev[p]  = argmin q
best_angle[p] = angle_between(q, p)
```

**Seeding:** The leftmost column's points are initialised with score = 0 (free starting nodes).

**Search radius:** Look-back is at least 1 column; if no adjacent points are found, the window expands leftward until candidates are discovered.

### 4.3 Optimal Path Termination & Backtracking

After processing all columns, the optimal end point is selected from the last 20 columns (to handle images where the trace ends before the right edge):

```python
end_point = argmin(best_score[p] for p in last_20_columns)
```

The full path is recovered by backtracking through `best_prev` until `None` is reached:

```python
path = []
current = end_point
while current is not None:
    path.append(current)
    current = best_prev[current]
```

### 4.4 Gap Interpolation

If two consecutive path points are not in adjacent columns (x gap > 1), the missing y-values are filled via **linear interpolation**:

```python
slope = (y2 - y1) / (x2 - x1)
for x in range(x1+1, x2):
    signal[x] = slope * (x - x2) + y2
```

The resulting array `signal[x]` contains one row-index (y-value) per column, representing the ECG trace in pixel coordinates.

---

## Stage 5 — Physical Unit Calibration

The raw signal is in image pixel coordinates (row indices, increasing downward). Three transformations convert it to clinical units.

### 5.1 Baseline Zeroing

The electrical baseline (isoelectric line) is estimated as the **statistical mode** of the signal values, then subtracted:

```python
zero_point  = mode(signal)   # most frequently occurring row value
signal_zero = signal - zero_point
```

Mode is preferred over mean/median because the isoelectric line is the most common y-value in a typical ECG.

### 5.2 Vertical Scaling (Pixels → Microvolts)

The chain of unit conversions:

```
pixels → grids → millimetres → millivolts → microvolts

μV_per_pixel = (1 / grid_px)          # grids per pixel
             × grid_size_mm           # mm per grid   (default: 1 mm)
             × (1 / volt_scale)       # mV per mm     (default: 1/10 = 0.1 mV/mm)
             × 1000                   # μV per mV

signal_μV = signal_pixels × μV_per_pixel × (−1)
```

The **−1 flip** is mandatory: image row-indices increase downward, but voltage increases upward.

Default calibration constants (standard ECG paper):
- `volt_scale = 10 mm/mV`  → 1 mm = 0.1 mV
- `grid_size_mm = 1 mm` (small grid)

### 5.3 Horizontal Scaling (Pixels → Seconds)

```
seconds_per_pixel = (1 / grid_px)        # grids per pixel
                  × grid_size_mm         # mm per grid   (default: 1 mm)
                  × (1 / paper_speed)    # s per mm      (default: 1/25 = 0.04 s/mm)
```

Default: `paper_speed = 25 mm/s`

This `sampling_period` is the temporal resolution of the digitized signal (analogous to 1/fs in a digital recorder).

### 5.4 Temporal Alignment (Multi-Lead Padding)

When multiple leads are captured from one ECG strip, leads may start at different x-positions in the image. Each lead's start offset (in seconds) is divided by `sampling_period` to get a pixel count, and the signal is **zero-padded on the left** by that amount. All signals are then **right-padded** to the same total length.

```python
pad_left  = int(lead.start_time / sampling_period)
pad_right = max_length - len(signal) - pad_left
```

This produces time-aligned signals for all leads starting at t = 0.

---

## Stage 6 — Export

All lead signals are collated into a 2-D matrix `(time_samples × n_leads)` and written to a delimited text file:

| Format | Delimiter |
|---|---|
| CSV | `,` |
| Tab-separated | `\t` |
| Space-separated | ` ` |

Each row is one time sample; each column is one lead (ordered by clinical lead ID). Values are in microvolts.

---

## Algorithm Summary for PPT

| Slide Topic | Algorithm / Method | Key Formula / Idea |
|---|---|---|
| Pre-processing | White-point normalization | `scale = 255 / mode(histogram)` |
| Rotation correction | Probabilistic Hough Transform | Mean of filtered line angles |
| Grid calibration | Normalized autocorrelation | R(τ) = corr(x[0:N-τ], x[τ:N]) |
| Sub-pixel grid period | Quadratic interpolation of R peak | `argmax(quadratic fit around peak)` |
| Signal binarization | Custom Otsu + Adaptive Hedging | Lower threshold until grid vanishes |
| Otsu threshold | Between-class variance maximization | σ²_B(k) = (μ_T·ω − μ)² / [ω(1−ω)] |
| Signal extraction | Viterbi Dynamic Programming | score = 0.5·dist + 0.5·angle_err |
| Backtracking | DP path recovery | Follow best_prev[] from end point |
| Voltage conversion | Unit chain: px→grid→mm→mV→μV | μV = px × (1/grid_px) × mm/grid × (1/voltScale) × 1000 × −1 |
| Time conversion | Unit chain: px→grid→mm→s | Δt = (1/grid_px) × mm/grid × (1/paperSpeed) |
| Baseline removal | Mode subtraction | signal -= mode(signal) |
| Temporal alignment | Zero-padding | pad = start_time / Δt |

---

## Data Flow Summary

```
INPUT: ColorImage (H × W × 3, BGR)
         │
         ▼  toGrayscale()  →  GrayscaleImage (H × W)
         │  whitePointAdjusted()
         │  toBinary(threshold)  →  BinaryImage (H × W, {0,1})
         │
     GRID PATH:
         │  sum(axis=0) → column_density[W]
         │  autocorrelation → R[W//2]
         │  find_peaks + quadratic interp → grid_period (float, pixels)
         │
     SIGNAL PATH:
         │  otsuThreshold (hill-climb) → k*
         │  adaptive hedging loop → BinaryImage (signal only)
         │  column scan → List[List[Point]]
         │  Viterbi DP → List[Point] (best path)
         │  interpolate gaps → signal[W] (pixel row values)
         │
     CALIBRATION:
         │  signal -= mode(signal)                       → zero'd
         │  signal *= μV_per_pixel × (−1)               → microvolts
         │  pad_left(start_time / Δt)                   → time-aligned
         │
OUTPUT: Dict[LeadId → np.ndarray (float64, μV)]
        Δt (float, seconds per sample)
```

---

© 2026 ECGenius Project
