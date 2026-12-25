# Website

The public website lives in `site/`. It is plain HTML and CSS with local artwork and system
fonts, and has no scripts, runtime dependencies, analytics, cookies, forms, remote fonts, or
third-party embeds. GitHub Pages still processes visitor requests to deliver the site; see
[GitHub's privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).

## Design

- Black and white, with the Ottno mark as the only colour. The page follows the reader's light
  or dark setting through `prefers-color-scheme`; there is no switch to maintain.
- System fonts. Labels, indexes and dates use the system monospaced face.
- Rules and a grid in place of cards and shadows. No animation.
- Text is sized in `rem`, links and buttons are at least 44 px tall, focus is always visible,
  and both appearances meet WCAG 2.2 AA contrast.
- The blue-to-black Ottno mark is used on light surfaces and the white mark on dark surfaces.
  Neither is recoloured or reshaped; see [TRADEMARKS.md](../TRADEMARKS.md).

## Editing and checking

```sh
node scripts/check-site.mjs
```

The check covers every page: local assets only, links and anchors that resolve, unique IDs,
text alternatives, a strict content security policy, canonical addresses, the sitemap, and that
each paper's PDF on the site is byte-for-byte the one in its `papers/<paper>/paper/` folder.

Serve `site/` with a local static server to preview it, for example
`python3 -m http.server --directory site`. Check narrow and wide screens, light and dark
appearance, keyboard focus, and 200% text size.

Links inside the site are relative, so it does not depend on being served from the root of its
address. The not-found page is the one exception: it is served at any depth, so it links from
the site root. GitHub's own address for the site, `https://ottno-labs.github.io/research/`,
redirects to `research.ottnoai.com`.

## Adding a paper

1. Put the paper in `papers/<year>-<short-name>/` with its own `README.md`, `paper/`, `data/` and
   `scripts/`.
2. Add `site/papers/<year>-<short-name>/index.html`, and copy the PDF beside it.
3. Add the paper to the list on `site/index.html`, to `site/sitemap.xml`, and to the table in
   the top-level `README.md`.
4. Run `node scripts/check-site.mjs`.

## Publishing

`.github/workflows/pages.yml` checks every pull request without deployment permissions, and the
check is required on `main`. Only `main` can upload the `site/` directory and deploy it. Actions are pinned to commit SHAs; the
deploy job alone receives `pages: write` and `id-token: write`. There is no deployment token or
DNS credential in the repository.

GitHub Pages uses **GitHub Actions** as its build source, and the `github-pages` environment
allows deployment only from `main`.

## Domain setup

The site's address is `research.ottnoai.com`.

1. Organization **Settings > Pages > Add a domain** verifies ownership of `ottnoai.com` for
   GitHub Pages and protects its subdomains against takeover by another GitHub account. Use the
   exact TXT name and value GitHub supplies, and keep the record permanently.
2. Set the repository's Pages custom domain to `research.ottnoai.com`, then create only a
   DNS-only CNAME from `research.ottnoai.com` to `ottno-labs.github.io`. Do not include the
   repository name in the CNAME target, and do not create wildcard records.
3. Wait for GitHub to issue its certificate, then enable **Enforce HTTPS**. Verify the public
   page, the certificate, and the HTTP-to-HTTPS redirect.

DNS and GitHub settings are external to this checkout. `site/CNAME` records the intended host,
but an Actions-based deployment takes the custom domain from the repository's Pages settings.
Remove the routing record before disabling Pages or deleting the site. Leave unrelated apex,
mail, and DNS records unchanged.

## Security boundaries

Each page's meta content security policy permits only local styles and images, and prohibits
scripts, network APIs, forms and embeds. It also sends a no-referrer policy via HTML. Only the
`site/` directory is uploaded.

GitHub Pages cannot set arbitrary response headers. A meta policy cannot enforce
`frame-ancestors`, and this site cannot configure HTTP `X-Frame-Options`, `Permissions-Policy`,
or HSTS itself. A DNS-only CNAME does not put the site behind a proxy or firewall.
