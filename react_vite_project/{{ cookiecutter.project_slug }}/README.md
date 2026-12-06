# {{ cookiecutter.project_name }}

{{ cookiecutter.project_description }}

A minimal React and Vite starter using TypeScript, Tailwind CSS, Oxlint, Oxfmt, and pnpm.

## Prerequisites

- Node.js 26 (see `.node-version`)
- pnpm 12.18.0

## Getting started

```sh
pnpm install --frozen-lockfile
pnpm dev
```

## Checks

```sh
pnpm lint
pnpm format
pnpm format:check
pnpm typecheck
pnpm build
```

Run `pnpm preview` after building to preview the production bundle locally.

## Hooks

This project uses `prek` for local checks. Install the hooks with:

```sh
prek install
```

The hooks run linting, formatting verification, and TypeScript type checking.

## pnpm workspace configuration

`pnpm-workspace.yaml` is included for project-level pnpm settings such as `minimumReleaseAge`. This is a single-package starter, not a multi-package workspace.
