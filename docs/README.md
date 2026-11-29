# Fabrica Documentation Site

Standalone documentation portal for the **Fabrica Cloth Folding Robot**, built with [Astro](https://astro.build/), [Starlight](https://starlight.astro.build/), and the shared [`@air-robotics/docs-theme`](https://github.com/aiandrobotics/air-robotics-website/tree/main/packages/theme).

This site runs locally on its own for authoring and previewing, and automatically aggregates into [`air-robotics.ai`](https://air-robotics.ai) at `/docs/fabrica/` when changes land on `main`.

---

## Prerequisites

- **Node.js**: `22 LTS` (or newer)
- **Package Manager**: `pnpm` `10+`
- **Git**: Configured with access to `github.com/aiandrobotics/air-robotics-website` (used to install `@air-robotics/docs-theme`)

Check your versions:

```bash
node -v
pnpm -v
```

---

## Quick Start (Run Locally)

You can run commands from inside `docs/` or directly from the repository root using `pnpm --dir docs`.

From root
```bash
pnpm --dir docs install & pnpm --dir docs dev
```



### 1. Install Dependencies

```bash
cd docs
pnpm install
```

*(From repo root: `pnpm --dir docs install`)*

### 2. Start the Local Dev Server

```bash
pnpm dev
```

*(From repo root: `pnpm --dir docs dev`)*

The local documentation server starts with hot reload at:

- **Local URL**: `http://localhost:4321`

To preview on another device on your local network (e.g., mobile responsiveness testing):

```bash
pnpm dev -- --host
```

To use a custom port if `4321` is already in use:

```bash
pnpm dev -- --port 4322
```

### 3. Typecheck, Build, and Preview Production Output

```bash
pnpm check
pnpm build
pnpm preview
```

`pnpm preview` serves the compiled static site from `docs/dist/` locally so you can verify the exact production output before pushing.

---

## Available Scripts

All scripts are defined in [`package.json`](./package.json):

| Command (inside `docs/`) | Command (from repo root) | Description |
|---|---|---|
| `pnpm dev` | `pnpm --dir docs dev` | Start the Astro development server at `http://localhost:4321` with live reload. |
| `pnpm check` | `pnpm --dir docs check` | Run `astro check && tsc --noEmit` to validate Astro/MDX and strict TypeScript types. |
| `pnpm build` | `pnpm --dir docs build` | Build the static production site into `docs/dist/`. |
| `pnpm preview` | `pnpm --dir docs preview` | Preview the built static output in `docs/dist/` locally. |

---

## Directory Structure

```text
docs/
├── astro.config.mjs           # Astro + Starlight config using createAirStarlightConfig()
├── package.json               # Scripts and dependencies (@air-robotics/docs-theme, Astro, Starlight)
├── pnpm-lock.yaml             # Locked dependency graph
├── tsconfig.json              # Strict Astro TypeScript configuration
├── public/                    # Static downloadable assets (STLs, PDFs, binaries)
└── src/
    ├── content.config.ts      # Starlight content collection definition
    └── content/
        └── docs/              # Documentation pages (.mdx / .md)
            ├── index.mdx          # Entrypoint (/docs/fabrica/)
            ├── getting-started.mdx
            ├── hardware-bom.mdx
            ├── assembly.mdx
            └── software.mdx
```

> **Note**: `docs/node_modules/`, `docs/dist/`, and `docs/.astro/` are generated locally and gitignored.

---

## Documentation Pages

| Order | File | Title | Scope |
|---|---|---|---|
| 1 | [`index.mdx`](./src/content/docs/index.mdx) | Fabrica Overview | Project overview, system architecture, and key capabilities. |
| 2 | [`getting-started.mdx`](./src/content/docs/getting-started.mdx) | Getting Started & Daily Operation | Build workflow, factory folding presets, button gestures, and E-Stop recovery. |
| 3 | [`hardware-bom.mdx`](./src/content/docs/hardware-bom.mdx) | Hardware, Wiring & BOM | Bill of materials, ESP32-S3 to PCA9685 wiring schematic, power isolation, and GPIO pinout. |
| 4 | [`assembly.mdx`](./src/content/docs/assembly.mdx) | 3D Printing & Assembly | Parametric FreeCAD modules, build-plate requirements, STL/STEP exports, and mechanical assembly. |
| 5 | [`software.mdx`](./src/content/docs/software.mdx) | Firmware & Mobile App | ESP-IDF v6.0.2 FreeRTOS architecture, flashing, host tests, and BLE mobile app control. |

### Related Subsystem READMEs

- **[Repository Root README](../README.md)** — Full project overview and quick start
- **[CAD & 3D Printing](../cad-designs/README.md)** — FreeCAD Python scripts, slicer profiles, and exports
- **[Embedded Firmware](../firmware/README.md)** — ESP32-S3 firmware, BLE GATT protocol, and host test suite
- **[Mobile Application](../mobile-app/README.md)** — BLE protocol spec and link to [`air-robotics-app`](https://github.com/aiandrobotics/air-robotics-app)

---

## Authoring Guidelines

### Adding or Editing Pages

Create or edit `.md` / `.mdx` files under `docs/src/content/docs/`. Every page must include Starlight frontmatter with `title` and `description` (and optional `sidebar.order`):

```mdx
---
title: My Guide Title
description: One-sentence summary of the page.
sidebar:
  order: 6
---
```

The sidebar is auto-generated from `docs/src/content/docs/` via `astro.config.mjs`.

### Internal Links

Always use **relative links** between documentation pages (for example, `./hardware-bom/` or `../assembly/`) rather than root-relative paths like `/hardware-bom/`. This ensures links work identically both when running standalone (`/hardware-bom/`) and when aggregated on `air-robotics.ai` (`/docs/fabrica/hardware-bom/`).

### Images & Assets

- **Content images**: Place images alongside content inside `docs/src/content/docs/` (e.g., `./images/diagram.png`) and reference them with relative paths so Astro optimizes them in both standalone and aggregated builds.
- **Downloadable files**: Place raw downloads (STL files, PDFs, firmware binaries) in `docs/public/`. When aggregated into the main website, these are served under `/robots/fabrica/...`.

### Responsive Design

- `@air-robotics/docs-theme` handles fluid media, scrollable tables, and light/dark themes automatically.
- Avoid hardcoded fixed pixel widths (e.g., `width="900px"`) in custom HTML or embeds.
- Keep table columns concise and always provide descriptive `alt` text on images.

---

## CI Validation & Deployment

The GitHub Actions workflow [`.github/workflows/docs.yml`](../.github/workflows/docs.yml) runs automatically on pull requests and pushes to `main` that modify `docs/**`:

1. **Validate & Build**: Installs dependencies with `pnpm 10` on `Node 22` and runs `pnpm check && pnpm build`.
2. **Website Sync (on `main`)**: Sends a `robot-docs-updated` `repository_dispatch` event to `aiandrobotics/air-robotics-website` (when `AIR_WEBSITE_DISPATCH_TOKEN` is configured) to trigger an automatic rebuild of the aggregated documentation site.

Before opening a PR, run the same checks locally:

```bash
pnpm --dir docs check && pnpm --dir docs build
```

---

## Troubleshooting

- **Updating the shared theme**: To pull the latest `@air-robotics/docs-theme` from `main`:
  ```bash
  pnpm --dir docs update @air-robotics/docs-theme
  ```
- **Git auth error installing `@air-robotics/docs-theme`**: Ensure your local Git credentials (SSH key or HTTPS credential helper) can access `github.com/aiandrobotics/air-robotics-website`.
- **Stale Astro content types**: Delete `docs/.astro/` and re-run `pnpm --dir docs check` or `pnpm --dir docs dev`.
