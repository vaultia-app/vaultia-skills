# UI Kit Setup

The Base UI React kit lives in the public `vaultia-templates` repository at `src/frontend/base-ui-react-kit`. It is copied into the project once; from then on the project owns the code and changes it freely.

## Decide whether to install

| Project | Do |
|---|---|
| Already has `packages/ui` from this kit (its `AGENTS.md` starts with "UI Kit (`@workspace/ui`)") | Use it. Do not reinstall or overwrite. |
| Has another design system or UI library | Use that. Install the kit only if the user asks, and never replace the existing one without approval. |
| React project (Next.js, Vite, Remix…) with no UI kit | Propose the kit in one line: it adds `packages/ui`, its dependencies, and theme wiring in the app. Install it (below) only after the user agrees; if they decline, build with the project's own components and styles. |
| Not React | Do not install. Apply the UX workflow with the project's own stack. |
| No file access (chat only) | Show the screen code inline and say it assumes the kit; link the kit's README. |

## Pinned source

Use this source for both the kit code and its rules:

- Repository: `https://github.com/vaultia-app/vaultia-templates`
- Commit: `09b7320cb810c4ddb3ffa5c53dcdd700f8be2e3c`
- Archive: `https://codeload.github.com/vaultia-app/vaultia-templates/tar.gz/09b7320cb810c4ddb3ffa5c53dcdd700f8be2e3c`
- Archive SHA-256: `a11d3856a4831ea51e019569b369090d33358b7e500342ee4ea7b1d5b3e222ef`

Download the archive into a temporary directory and verify its SHA-256 before extracting or using its contents. On a mismatch or unavailable source, stop setup and report the problem; do not fall back to a branch, tag, mirror, or latest package. Updating this pin requires reviewing the new kit and updating the digest together.

## Read the kit rules

Before writing UI code, read the kit's `AGENTS.md`:

- Installed kit: `packages/ui/AGENTS.md` (the project's copy is the source of truth).
- Not installed yet: read `src/frontend/base-ui-react-kit/AGENTS.md` from the verified archive above. For planning without the archive, follow `component-map.md` and `visual-design.md`; do not claim the kit is installed.

## Install

Only after the user agreed to install (above).

1. **Copy the kit** from `src/frontend/base-ui-react-kit` in the verified archive into a new `packages/ui` directory (monorepo). Keep its `LICENSE` and `THIRD_PARTY_NOTICES.md`: the kit's MIT license and the notices for the shadcn/ui code it adapts must stay with every copy. Inspect the kit's package manifest and scripts before running its code. If `packages/ui` already exists, return to the decision table above. If download or extraction is unavailable, stop setup and ask the user to provide the pinned archive for verification; do not rewrite the kit from memory.
2. **Package name.** Keep `@workspace/ui`, or rename it to the project scope (for example `@acme/ui`) by replacing `@workspace/ui` across `packages/ui` and the app.
3. **TypeScript config.** If the monorepo has a shared tsconfig, make `packages/ui/tsconfig.json` extend it and keep its `paths`.
4. **Dependencies.** Add `"@workspace/ui": "workspace:*"` to the app. Make sure the app has `tailwindcss` v4, `@tailwindcss/postcss` (or the Vite plugin), and `tw-animate-css`. Reuse the project's locked versions where compatible; resolve new dependencies to exact versions and retain the resulting lockfile. Review lifecycle scripts before allowing them to execute. Install with the project's package manager.
5. **Styles.** In the app's Tailwind entry CSS:
   ```css
   @import 'tailwindcss';
   @import 'tw-animate-css';
   @import '@workspace/ui/styles/theme.css';
   @source '<relative path to packages/ui/src>';
   ```
   Add base styles: `* { @apply border-border; }` and `body { @apply bg-background text-foreground; }`.
6. **Theme and locale.** On `<html>`, set `data-theme={DEFAULT_THEME}`; for dark mode, toggle the `dark` class (for example `next-themes` with `attribute='class'`). Wrap the app in `<UiLocaleProvider locale='vi'>` for Vietnamese defaults (`'en'` is the default).
7. **Single-app repository (no workspaces).** Still copy to `packages/ui`, add its dependencies to the app's `package.json`, and map the alias in the app's tsconfig: `"@workspace/ui": ["./packages/ui/src/index.ts"]`, `"@workspace/ui/*": ["./packages/ui/src/*"]`.
8. **Verify.** Run the app's typecheck and build, and `bun run theme:check` (or `node scripts/build-theme.mjs --check`) in `packages/ui`. Render one kit component on a page to confirm styles load.

## After install

- Screens and feature components go in the app (for example `apps/web/src/app/...` and `apps/web/src/components/<feature>/`), never in `packages/ui`.
- Generic, reusable UI that the kit lacks goes in `packages/ui` following its `AGENTS.md` (right atomic level, Base UI primitive, `cva`, `data-slot`, semantic tokens, locale strings).
