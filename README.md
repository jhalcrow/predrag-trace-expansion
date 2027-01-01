# Walkabout on a Square Lattice

LaTeX typesetting, vector SVG figures, and companion verification for Predrag Cvitanović's December 30, 2026 café notes:
[*Oh, Lord, won't you buy me a robot of my own*](https://chaosbook.blogspot.com/2026/12/oh-lord-wont-you-buy-me-robot-of-my-own.html),
covering the diagrammatic trace expansion of the spatiotemporal stability exponent for reaction–diffusion coupled map lattices (companion to Sect. II of Lippolis, Choi, and Cvitanović, [`arXiv:2612.43561`](https://arxiv.org/abs/2612.43561)).

## Contents

- **[`walkabout_trace_expansion.pdf`](walkabout_trace_expansion.pdf)** — Compiled LaTeX PDF (with embedded vector figures).
- **[`walkabout_trace_expansion.tex`](walkabout_trace_expansion.tex)** — Standalone LaTeX document using `ChaosBook` / `defsCML.tex` macros:
  - **Section 1:** Faithful transcription of Pages 1–4 of the handwritten notes (including marginal queries).
  - **Section 2:** Resolution of the marginal queries and mathematical verification comparing closed lattice walks on infinite spacetime $\mathbb{Z}^2$ (Brillouin-zone stability exponent $\lambda_c$), the finite $[2\!\times\!1]_0$ torus, and the finite checkerboard $[2\!\times\!1]_1$ torus.
- **[`index.html`](index.html)** — Browser-rendered view with MathJax and embedded SVG figures, live at **[https://jhalcrow.github.io/predrag-trace-expansion/](https://jhalcrow.github.io/predrag-trace-expansion/)**.
- **[`figSrc/inkscape/generate_svgs.py`](figSrc/inkscape/generate_svgs.py)** — Pure-Python script used to generate the initial SVG figures.
- **`figSrc/inkscape/`** — Standalone publication-quality Inkscape SVG figures (tightly cropped to graphics bounds), paired with vector PDF counterparts in **`figs/`** for zero-dependency LaTeX builds:
  - [`fig1_vertex.svg`](figSrc/inkscape/fig1_vertex.svg) / [`vertexCML.svg`](figSrc/inkscape/vertexCML.svg) — Page 1: Reaction–diffusion hopping vertex $\mathcal{K} = \frac{a}{2}(\mathsf{r}_1 + \mathsf{r}_1^{-1}) - \mathsf{r}_2$
  - [`fig2_rooted_tree.svg`](figSrc/inkscape/fig2_rooted_tree.svg) — Page 2: Rooted directed ternary walk tree ($3^h$ walks)
  - [`fig2b_feynman_rules.svg`](figSrc/inkscape/fig2b_feynman_rules.svg) — Page 2: Diagrammatic rules for diagonal site vertices and directed links
  - [`fig3a_folded_sketch.svg`](figSrc/inkscape/fig3a_folded_sketch.svg) — Page 3: Folded graph sketch
  - [`fig3b_one_hop.svg`](figSrc/inkscape/fig3b_one_hop.svg) — Page 3: One-hop time-like self-loop
  - [`fig4_two_hop_walks.svg`](figSrc/inkscape/fig4_two_hop_walks.svg) — Page 4: Six two-hop walk diagrams
  - [`fig5_corrected_walks.svg`](figSrc/inkscape/fig5_corrected_walks.svg) — Companion comparison: $\mathbb{Z}^2$ vs. $[2\!\times\!1]_0$ torus vs. $[2\!\times\!1]_1$ checkerboard torus

## Key Verification Highlights

1. **Marginal queries (*"within a primitive cell"* / *"not sure about this $d_{00}$ root"*):** On a non-constant periodic state ($d_{00} \neq d_{10}$), one must sum over all $N_{\mathbb{A}} = LT$ distinct root sites $z_0 \in \mathbb{A}$ and divide by $N_{\mathbb{A}}$, using inverse site weights $d_z^{-1}$.
2. **All temporal $U$-hops drop out on infinite $\mathbb{Z}^2$:** Because $\mathcal{K}$ has only forward time steps ($\Delta t = +1$, no $\mathsf{r}_2^{-1}$), no walk containing a $U$-hop can close on $\mathbb{Z}^2$. Summing all purely spatial even-length closed walks gives
   $$\lambda - \lambda_0 = -\sum_{m=1}^{\infty} \frac{1}{2m}\binom{2m}{m}\left(\frac{a^2}{4\,d_{00}d_{10}}\right)^m = \ln\!\left(\frac{1 + \sqrt{1 - a^2/(d_{00}d_{10})}}{2}\right),$$
   reproducing Eq. (69) of `arXiv:2612.43561` identically.
3. **Finite $[2\!\times\!1]_0$ vs. $[2\!\times\!1]_1$ tori:** On $[2\!\times\!1]_0$ ($S=0$), $U$ is a self-loop at both $00$ and $10$, so the four mixed walks $UL, LU, UR, RU$ do not close; instead $LL, RR, UU$ close. Those four mixed walks *do* close on the tilted checkerboard $[2\!\times\!1]_1$ ($S=1$), where $U$ flips parity $00 \leftrightarrow 10$.

## Building the LaTeX PDF

With TeX Live, MiKTeX, or Tectonic installed (no `--shell-escape` or Inkscape required, since vector PDFs live alongside the SVGs in `figs/`):

```bash
pdflatex walkabout_trace_expansion.tex
# or:
tectonic walkabout_trace_expansion.tex
```
