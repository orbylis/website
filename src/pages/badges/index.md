---
title: 'Install badges | Orbylis Desktop'
description: 'A badge for your site or README that opens your app in Software on Orbylis Desktop.'
h1: 'Install badges'
lead: 'Link to your app in Software from your website or README.'
---

Use either badge for any app in the [App Catalog](/apps/catalog/). It links to
`https://orbylis.org/get/<app id>/`, which opens the app in Software on Orbylis Desktop and says what it needs
everywhere else.

## Dark

![Install now on Orbylis Desktop](/assets/badges/install-on-orbylis-dark.svg){: width="250" height="68" }

[Download the dark badge](/assets/badges/install-on-orbylis-dark.svg){: download="" }

~~~html
<a href="https://orbylis.org/get/com.example.App/">
  <img src="https://orbylis.org/assets/badges/install-on-orbylis-dark.svg"
       alt="Install now on Orbylis Desktop" width="250" height="68">
</a>
~~~

~~~markdown
[![Install now on Orbylis Desktop](https://orbylis.org/assets/badges/install-on-orbylis-dark.svg)](https://orbylis.org/get/com.example.App/)
~~~

## Light

![Install now on Orbylis Desktop](/assets/badges/install-on-orbylis-light.svg){: width="250" height="68" }

[Download the light badge](/assets/badges/install-on-orbylis-light.svg){: download="" }

~~~html
<a href="https://orbylis.org/get/com.example.App/">
  <img src="https://orbylis.org/assets/badges/install-on-orbylis-light.svg"
       alt="Install now on Orbylis Desktop" width="250" height="68">
</a>
~~~

~~~markdown
[![Install now on Orbylis Desktop](https://orbylis.org/assets/badges/install-on-orbylis-light.svg)](https://orbylis.org/get/com.example.App/)
~~~

## Using them

- Link the badge to your app's own `/get/` page.
- Keep its proportions, and leave clear space around it of at least a quarter of its height.
- Show it at least 44 pixels high.
- Don't recolour it, edit its lettering or add effects.
