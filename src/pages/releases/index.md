---
title: 'Releases | Orbylis Desktop'
description: 'The latest Orbylis Desktop release, with its download files and checksums.'
h1: 'Releases'
lead: 'The newest published release.'
---

{%- if data.downloads %}

## {{ data.downloads.version }}

Released {{ data.downloads.date }}. Download it from the [download page](/download/), which also shows how to verify it.

| File | SHA-256 |
|---|---|
{%- for f in data.downloads.files %}
{#- A file split into parts is not on the release as a whole, so it gets its checksum but no link #}
{%- set split = data.downloads.files | selectattr("name", "equalto", f.name ~ ".part00") | list %}
| {% if split %}{{ f.name }} (join the parts){% else %}[{{ f.name }}]({{ f.url }}){% endif %} | <code>{{ f.sha256 }}</code> |
{%- endfor %}

System image: <code>{{ data.downloads.image }}</code>

All releases and their notes are on [GitHub](https://github.com/orbylis/installer/releases).

{%- else %}

No release has been published yet.

{%- endif %}
