---
title: 'Set up for app development | Orbylis Desktop'
description: 'Install the Orbylis SDK and Flatpak Builder, and the tools recommended for writing Orbylis apps.'
section: appdev
h1: 'Set up your computer'
lead: 'One command on Orbylis; two on other Linux systems.'
---

## What you need

- Orbylis Desktop, or another Linux system with Flatpak. The SDK is x86_64 only for now.
- The Orbylis SDK and runtime.
- Flatpak Builder.

## On Orbylis

This installs the SDK, the runtime and Flatpak Builder, matching your Orbylis release:

```bash
orbylis-dev sdk
```

If your system doesn't have that command yet, install them yourself from the **Orbylis Apps** source, which is already set up:

```bash
flatpak install orbylis org.orbylis.Sdk//27.0 org.orbylis.Platform//27.0 org.flatpak.Builder//stable
```

## On another distribution

Add the Orbylis Apps source, then install from it:

```bash
flatpak remote-add --if-not-exists orbylis https://flatpak.orbylis.org/27.0/orbylis.flatpakrepo
```

```bash
flatpak install orbylis org.orbylis.Sdk//27.0 org.orbylis.Platform//27.0 org.flatpak.Builder//stable
```

The version number (27.0) matches the Orbylis release.

The Orbylis Apps source is signed. Flatpak 1.17.1 or newer checks the signatures, and Orbylis turns that on for you.

## Recommended tools

| Tool | For | On Orbylis |
|---|---|---|
| Code | Editing, with a built-in terminal | Included |
| Terminal | Building and running | Included |
| Git and GitHub CLI | Version control, releases, pull requests | Included |
| Flatpak Builder | Building and installing your app | Installed above |
| GTK Inspector | Inspecting widgets and CSS while your app runs | In the SDK |
| `appstreamcli`, `desktop-file-validate` | Checking your app's metadata | In the SDK |

`orbylis-dev setup` sets up Git, an SSH key and GitHub sign-in. You don't need to install compilers on your system: they're in the SDK.

Next: [what's in the SDK](../sdk/).
