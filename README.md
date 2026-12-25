# DEVKRAPA CORRIDOR — Interactive 3D Township & Blender Pipeline

Complete 3D real estate township showcase for **Devkrapa Corridor** (Siddham Infra Projects Pvt. Ltd.), built from the 23-page brochure masterplan and architectural photo gallery.

## What's Inside This Package

```text
devkrapa-corridor-nrkproject-complete/
├── index.html                           # Complete interactive 3D Web App (Three.js r165, works standalone & on GitHub Pages)
├── package.json                         # Vite dev/build config
├── vite.config.js                       # Relative base path config for GitHub Pages
├── .gitignore
├── data/
│   └── masterplan_plots.json            # Verified Page 23 plot numbers/sizes + clearly marked assumed dimensions
├── blender/
│   ├── devkrapa_corridor_cycles.py      # Complete Blender 4.x/5.x Cycles script (builds .blend + 5 renders)
│   └── devkrapa_corridor_eevee_pro.py   # Fast integrated-GPU EEVEE Next script (Procedural + PBR + Instancing + Fountain Particles + Bloom)
├── scripts/
│   └── deploy_github.ps1                # One-click PowerShell upload script for GitHub 'nrkproject'
└── README.md                            # Setup, Blender export & GitHub Pages guide
```

## Quick Start: Web 3D Township

### Option A: Open Directly (No Install)
Double-click `index.html` or run a local server (`npx vite` / VS Code Live Server).

### Option B: Upload to GitHub (`nrkproject`)
Run in PowerShell inside this extracted folder:
```powershell
.\scripts\deploy_github.ps1 -GitHubUsername "YOUR_GITHUB_USERNAME"
```
Then open **Settings -> Pages -> Branch: `main` -> Save**. Your live site will be ready at:
`https://YOUR_GITHUB_USERNAME.github.io/nrkproject/`

## Quick Start: Blender 3D Project & High-Res Renders
1. Open **Blender 4.x / 5.x** -> **Scripting** tab -> **Open** `blender/devkrapa_corridor_cycles.py` (for photoreal Cycles + `.blend` save) or `blender/devkrapa_corridor_eevee_pro.py` (for fast integrated-GPU preview).
2. Press **Run Script** (`Alt + P`).
3. Outputs (`.blend` file and renders) are saved to `C:\Users\<YourUser>\Devkrapa_Corridor_3D\`.
4. To export `.glb` for Three.js: **File -> Export -> glTF 2.0 (.glb)**.

## Interactive Controls (`index.html`)
- **Orbit / Direct Views:** Click any camera button (Aerial, Top-Down, Entrance Gate, Garden-1, Lotus Fountain, Water Tower, Brick House Close-Up). No auto-rotation.
- **Walk / First-Person / Third-Person:** Switch exploration mode and use `W A S D` / Arrow Keys + `Shift` to run + Mouse drag to look (or on-screen Joystick on mobile).
- **Drive SUV:** Switch to SUV Mode and drive with `W A S D` / Arrow Keys.
- **Enter Any House:** Click any residential plot -> click **Explore Interior** to step inside the furnished 3D house (Living Room, Bedroom, Kitchen, Bathroom) -> click **Exit to Township** to return.
- **5 Lighting Modes:** Morning, Afternoon, Sunset, Evening, Night (streetlights on road edges turn on automatically with controlled reflections).
