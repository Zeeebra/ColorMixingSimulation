# ColorMixingSim — Subtractive Dye Mixing (Beer–Lambert RGB)

A small, practical simulator for **dye solution color mixing** using a subtractive model based on the **Beer–Lambert law**. Colors are provided as sRGB triplets; the simulator converts to **linear-light** first, mixes in **optical density (absorbance) space**, then converts back to sRGB.

> ⚠️ This is a **3‑band RGB approximation** of spectral mixing. For production‑grade color science, use per‑wavelength absorbance spectra and CIE colorimetry.

---

## Features

- `mix_rgb_3colors(c1, c2, c3, ratio, concentration)` — subtractive mixing of three dyes via Beer–Lambert (per‑channel OD).
- `ratio_pool_gen(c1_lim, c2_lim, c3_lim, interval)` — grid generator for all 3‑tuples (r1,r2,r3) that **sum to 1** within given bounds.
- sRGB ↔ linear conversion handled internally for physically meaningful math.
- Handy default dye swatches (`fuchsia`, `neon_yellow`, `sky_blue`) and a randomized target example.

---

## Project Structure

```
.
├── modules.py          # core functions + demo main
├── requirements.txt    # pinned deps for Python ≥3.10
└── main.ipynb          # (optional) scratch notebook
```

---

## Quickstart

### 1) Environment
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -U pip
pip install -r requirements.txt
```

> If you previously installed the **wrong package** (`modal`) instead of **`modAL`**, uninstall it:
> ```bash
> python -m pip uninstall -y modal modal-client
> ```

### 2) Run the built‑in demo
`modules.py` contains a small `__main__` block that mixes colors and draws a patch grid.

```bash
python modules.py
```

> In some environments you may need to explicitly show the figure:
> ```python
> import matplotlib.pyplot as plt
> plt.show()
> ```

---

## Usage (API)

### `mix_rgb_3colors(c1=(255,1,1), c2=(1,255,1), c3=(1,1,255), ratio=[0.33,0.33,0.34], concentration=1) -> tuple[int,int,int]`
**Subtractive mixing** of three dye swatches using Beer–Lambert in an RGB‑band approximation.

- **Parameters**
  - `c1, c2, c3`: dye colors as sRGB `(R,G,B)` in `0..255`. Each triplet represents the **transmittance color** of a solution at unit strength/path.
  - `ratio`: relative **mixing weights** for the three solutions. They don’t need to sum to 1; only their relative proportions matter here.
  - `concentration`: scalar multiplier applied to the **total absorbance**. Lower values ≈ *diluted* (brighter); higher values ≈ *more ink* (darker).
- **Returns**: mixed color as sRGB `(R,G,B)` in `0..255`.

**How it works**
1. sRGB → **linear light** per channel.
2. Linear → **transmittance** `T` (proxy for broad RGB bands).
3. Convert to **optical density** `OD = -log10(T)`.
4. **Add absorbances**: `OD_mix = (r1*OD1 + r2*OD2 + r3*OD3) * concentration`.
5. `T_mix = 10^(-OD_mix)` → linear → sRGB.

> 💡 Tip: Pure primaries with zeros (e.g., `(255,0,0)`) behave like infinite absorbance in the “blocked” channels and can make mixes go very dark. Use small leakage (e.g., `(255,16,16)`) or reduce `concentration`.

### `ratio_pool_gen(c1_lim=[0,1], c2_lim=[0,1], c3_lim=[0,1], interval=0.1) -> list[list[float]]`
Generate a grid of ratios with step `interval` where each triple `(r1,r2,r3)` **sums to 1.0** (within a tight tolerance) and each `r_i` falls in its `[min,max]` limits.

- **Parameters**
  - `*_lim`: inclusive bounds per ratio.
  - `interval`: grid spacing (e.g., `0.1`, `0.05`, `0.02`). Smaller → finer search → more combinations.
- **Returns**: list of `[r1, r2, r3]` floats.

---

## Examples

### Basic mix
```python
from modules import mix_rgb_3colors

red   = (255,  16,  16)
green = ( 16, 255,  16)
blue  = ( 16,  16, 255)

# yellow-ish from red+green (no blue), diluted
print(mix_rgb_3colors(red, green, blue, ratio=[0.5, 0.5, 0.0], concentration=0.25))
```

### Visualize patches
```python
import numpy as np, matplotlib.pyplot as plt
from modules import mix_rgb_3colors

c1, c2, c3 = (255,16,16), (16,255,16), (16,16,255)
mix = mix_rgb_3colors(c1, c2, c3, ratio=[0.5,0.5,0], concentration=0.25)

img = np.array([[c1, c2, c3, mix]], dtype=float)/255.0
plt.imshow(img)
plt.axis("off")
plt.show()
```

### Generate ratio grid
```python
from modules import ratio_pool_gen
grid = ratio_pool_gen(interval=0.1)   # 66 triples for 0.1 steps
print(len(grid), grid[:5])
```

---

## Notes & Caveats

- **Approximation**: RGB channels are **broad bands**, not spectra. Real dye mixing is better modeled per‑wavelength with measured ε(λ) and CIE colorimetry.
- **Gamma**: All absorbance/transmittance math is run in **linear** space; helper functions convert from/to sRGB.
- **Numerics**: A small floor (e.g., `1e‑6`) prevents `log10(0)`. Extremely saturated inputs may still push results very dark.
- **Performance**: For sweeping many ratios, prefer vectorized NumPy workflows or pre‑compute OD for each dye and reuse.

---

---

## Roadmap / Ideas

- Add **per‑wavelength** Beer–Lambert mixing with real dye spectra (CSV) and CIE XYZ → sRGB conversion.
- Support **N‑dye** mixing and per‑dye concentration & path length.
- Invert mixing (search for a ratio to hit a **target sRGB** within a tolerance).
- Simple **GUI** slider demo (Streamlit or Jupyter Widget).

---

## License

Add your chosen license here (e.g., MIT).

---

## Acknowledgements

- sRGB transfer function (IEC 61966‑2‑1) and standard color pipeline concepts.
- Beer–Lambert law for modeling solution absorbance.

---

## Bayesian Optimization & Color Matching (as implemented in `main.ipynb`)

The notebook performs **Bayesian optimization** to match a **target color** produced by your dye mixer.

### Key pieces from the notebook

- **Target function** (maximize inverse distance in sRGB):
```python
def inverse_color_diff(target=(255,255,255), design=(1,1,1)) -> float:
    """
    Create a target function for color optimization.
    Maximizing this function output means reducing the difference between design color and target color
    """
    diff = math.dist(target, design)
    return 1/(diff+1)
```
> Here, `design` is the mixed RGB from `mix_rgb_3colors(...)`. Larger is better (closer to target).

- **GP surrogate & acquisition (modAL + scikit-learn):**
```python
from modAL.models import BayesianOptimizer
from modAL.acquisition import max_EI
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern

kernel = 1.0 * Matern(length_scale=1.0, nu=1.5)
gp = GaussianProcessRegressor(kernel=kernel, n_restarts_optimizer=10)
optimizer = BayesianOptimizer(estimator=gp, query_strategy=max_EI)  # EI = Expected Improvement
```

- **Initial design from ratio pool:**
```python
# ratio_pool, fuchsia, neon_yellow, sky_blue, target_RGB come from modules.py
ratio_init_idx = np.random.choice(np.array(np.shape(ratio_pool)[0]), size=5)
ratio_init = np.array(ratio_pool)[ratio_init_idx]
RGB_init = [mix_rgb_3colors(fuchsia, neon_yellow, sky_blue, ratio=r) for r in ratio_init]
y_init = np.array([inverse_color_diff(target=target_RGB, design=x) for x in RGB_init])
optimizer.teach(ratio_init, y_init)
ratio_pool_updated = np.delete(ratio_pool, ratio_init_idx, axis=0)
```

- **Iterative loop (conceptual):**
  1. Use **Expected Improvement** (`max_EI`) over the remaining `ratio_pool_updated` to pick the next candidate ratio `(r1, r2, r3)` on the simplex.
  2. Evaluate the mixer to get `RGB_id = mix_rgb_3colors(...)` and score `y_id = inverse_color_diff(target_RGB, RGB_id)`.
  3. Update the GP via `optimizer.teach(ratio_id, y_id)`.
  4. Repeat until max iterations or improvement stalls.
  5. Report the best ratio and the resulting color; visualize alongside `target_RGB` with `imshow`.

> Note: In the current notebook the **variables** used are `ratio_pool`, `ratio_init`, `RGB_init`, `y_init`, `ratio_pool_updated`; dyes are `fuchsia`, `neon_yellow`, `sky_blue`; the **target** is `target_RGB` created in `modules.py`.

### Practical notes

- **Search space**: ratios on the 2-simplex (`r1>=0, r2>=0, r3=1-r1-r2, r3>=0`). The notebook samples/queries over a discrete grid (`ratio_pool`) generated at a chosen `interval` (e.g., 0.02).
- **Objective**: Euclidean distance in sRGB transformed to a **bounded maximization** via `1/(1+dist)`.
- **Kernel**: Matern(ν=1.5) with `n_restarts_optimizer=10` (robust, works well on small, noisy objectives).
- **Acquisition**: Expected Improvement (EI) from `modAL.acquisition.max_EI`.
- **Concentration**: The current notebook optimizes **ratios only** (concentration stays fixed in `mix_rgb_3colors`). You can extend the design vector to include `concentration` if desired.

### Reproduce/extend the BO in code

```python
# Given target_RGB and ratio_pool from modules.py
ratio_init_idx = np.random.choice(len(ratio_pool), size=5, replace=False)
ratio_init = np.array(ratio_pool)[ratio_init_idx]
RGB_init = [mix_rgb_3colors(fuchsia, neon_yellow, sky_blue, ratio=r) for r in ratio_init]
y_init = np.array([inverse_color_diff(target=target_RGB, design=rgb) for rgb in RGB_init])

optimizer.teach(ratio_init, y_init)

# Example next-step candidate selection (conceptual; see notebook for exact call):
# r_next = optimizer.query(ratio_pool_updated)  # using EI under the hood
# rgb_next = mix_rgb_3colors(fuchsia, neon_yellow, sky_blue, ratio=r_next)
# y_next = inverse_color_diff(target=target_RGB, design=rgb_next)
# optimizer.teach([r_next], [y_next])
```

For best perceptual matching, consider switching the objective to **ΔE (CIE Lab)** instead of raw sRGB distance; the rest of the BO loop stays identical.
