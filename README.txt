Rydberg UDG v4
Open index.html directly: default origin free; 37 built-in C6 records; Aquila hardware template. No local install needed for built-ins.
Unlisted state: download parameterized ARC notebook from physics dialog, upload it to Colab and run cells; paste signed cyclic C6. Cloud network and account may be required. Scalar perturbation only; check degeneracy and convergence.
Optional local ARC: run start_arc.ps1 using existing 3.10.2 Python; see v3 instructions below.
Public deployment: upload index.html to GitHub Pages; no Python service is hosted.

Rydberg UDG Interactive Explorer v3

1. index.html: directly open offline in Chrome/Edge. Built-in C6 data and manual input work without Python.
2. For uncommon atom settings, run start_arc.ps1 in PowerShell. Default interpreter D:\emu\.venv_arc3102\Scripts\python.exe (ARC 3.10.2). The browser opens http://127.0.0.1:8765/. Alternatively:
   powershell.exe -NoProfile -ExecutionPolicy Bypass -File "<extracted folder>\start_arc.ps1"
   or specify -Python "<path to Python>".
   Open Physics parameters / ARC, choose species, n, orbital, mj, theta, phi, nRange and cutoff, then click ARC calculation. Ctrl+C stops the service. No public server or CORS access; the local browser page calls Python on loopback. ARC calculations cached in memory during each session. No dependency installations or edits to graphsolver.
3. GitHub Pages: upload index.html to repository root; Settings > Pages > Deploy from a branch > main / (root). Static site can use built-in data and direct input; to call ARC, start the local service and use Open local ARC page, which passes current settings in the URL hash. GitHub Pages does not execute Python.
4. Data: PRX Quantum 6, 010301, DOI 10.1103/PRXQuantum.6.010301, Cs 80S C6/2pi=-3376 GHz um^6 in ARC sign convention, Omega/2pi=2.7 MHz. Rb-85 60..90 S1/2 mj=+1/2: ARC 3.8 tutorial's Rubidium() (alias Rubidium85), theta=phi=0, nRange=5, cutoff=35 GHz, rounded integers. Rb-87 except Aquila 70S scalar requires ARC or manual C6; do not silently substitute Rb-85.
5. Actual ARC calculations use 3.10.2 degenerate perturbation, same-state homonuclear pair, prepared-state weighted mean (not a single eigenchannel), with weighted RMS and max overlap. Scalar rB is a reference, not a full anisotropic or time-dependent simulation. V=-C6/R^6 under ARC convention; use magnitude in rB. Positive C6 (attraction) does not imply a repulsive blockade. Upstream edits without matching built-in C6 retain the previous coefficient and mark it stale, never estimate via n^11. No real excitation probabilities are computed.
6. Free origin: same color law for nearest-neighbor and overall LU modes. Center-distance mode uses a conditional-mixture illustration, not a self-consistent solution. All settings are included in URL hash and export footer; only sharing settings does not share user files.
