// Checks the static website in site/ before it is published. Run: node scripts/check-site.mjs
import assert from "node:assert/strict";
import { readFile, readdir, lstat } from "node:fs/promises";
import { dirname, resolve, relative, extname, join } from "node:path";
import { fileURLToPath } from "node:url";

const repo = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const root = resolve(repo, "site");
const host = "https://research.ottnoai.com";
const allowed = new Set([".html", ".css", ".svg", ".png", ".txt", ".xml", ".pdf"]);
const directives = [
  "default-src 'none'", "script-src 'none'", "style-src 'self'", "img-src 'self'",
  "connect-src 'none'", "object-src 'none'", "base-uri 'none'", "form-action 'none'",
];

async function listFiles(directory) {
  const files = [];
  for (const name of await readdir(directory)) {
    const path = resolve(directory, name);
    const stat = await lstat(path);
    assert(!stat.isSymbolicLink(), `Do not publish symlinks: ${path}`);
    if (stat.isDirectory()) {
      files.push(...await listFiles(path));
    } else {
      assert(stat.isFile(), `Not a regular file: ${path}`);
      assert(allowed.has(extname(name)) || name === "CNAME", `Unexpected public file: ${path}`);
      files.push(path);
    }
  }
  return files;
}

const files = await listFiles(root);
const pages = new Map();
for (const path of files.filter((file) => extname(file) === ".html")) {
  pages.set(path, await readFile(path, "utf8"));
}
assert(pages.has(resolve(root, "index.html")), "The site needs a home page");

function idsOf(html) {
  return [...html.matchAll(/\bid="([^"]+)"/g)].map((match) => match[1]);
}

// Where a local link points: a file, or the index.html of a directory.
async function target(page, url) {
  const [file, fragment] = url.split("#");
  const rooted = file.startsWith("/");
  // Only the not-found page may use links from the site root, because it is served at any depth.
  assert(!rooted || relative(root, page) === "404.html", `Use a relative link in ${relative(root, page)}: ${url}`);
  let path = file ? resolve(rooted ? root : dirname(page), rooted ? `.${file}` : file) : page;
  assert(!relative(root, path).startsWith(".."), `Link leaves the site in ${relative(root, page)}: ${url}`);
  const stat = await lstat(path).catch(() => null);
  if (stat?.isDirectory()) path = join(path, "index.html");
  assert((await lstat(path).catch(() => null))?.isFile(), `Missing resource in ${relative(root, page)}: ${url}`);
  if (fragment) {
    assert(pages.has(path), `Fragment on a file that is not a page: ${url}`);
    assert(idsOf(pages.get(path)).includes(fragment), `Missing anchor in ${relative(root, page)}: ${url}`);
  }
}

const canonicals = [];
for (const [path, html] of pages) {
  const name = relative(root, path);
  assert(html.includes('<html lang="en">'), `Declare the page language: ${name}`);
  assert(html.includes('name="viewport"'), `Keep the page responsive: ${name}`);
  assert(!/<(?:script|iframe|form|object|embed|base)\b/i.test(html), `No scripts, embeds or forms: ${name}`);
  assert(!/\son\w+\s*=|\sstyle\s*=|<style\b/i.test(html), `No inline handlers or styles: ${name}`);
  const policy = html.match(/http-equiv="Content-Security-Policy" content="([^"]+)"/)?.[1];
  assert(policy, `Set a content security policy: ${name}`);
  for (const directive of directives) {
    assert(policy.split(";").some((value) => value.trim() === directive), `Missing ${directive}: ${name}`);
  }
  assert(!/unsafe-inline|unsafe-eval/.test(policy), `Keep the policy strict: ${name}`);
  assert(/name="color-scheme" content="light dark"/.test(html), `Follow the reader's light or dark setting: ${name}`);
  assert(/<title>[^<]+<\/title>/.test(html), `Give the page a title: ${name}`);
  assert.equal((html.match(/<h1\b/g) || []).length, 1, `One main heading per page: ${name}`);
  assert(html.includes('id="main"'), `Mark the main content: ${name}`);
  const ids = idsOf(html);
  assert.equal(ids.length, new Set(ids).size, `IDs must be unique: ${name}`);
  for (const match of html.matchAll(/\b(href|src|srcset)="([^"]+)"/g)) {
    const [, attribute, url] = match;
    if (url.startsWith("https://")) {
      assert.equal(attribute, "href", `Serve all resources locally: ${name}`);
      continue;
    }
    assert(!/^[a-z][a-z0-9+.-]*:|^\/\//i.test(url), `Unsafe URL in ${name}: ${url}`);
    await target(path, url);
  }
  for (const image of html.matchAll(/<img\b[^>]*>/g)) {
    assert(/\balt="/.test(image[0]), `Images need text alternatives: ${name}`);
    assert(/\bwidth="\d+"/.test(image[0]) && /\bheight="\d+"/.test(image[0]), `Reserve image space: ${name}`);
  }
  if (name !== "404.html") {
    const canonical = html.match(/<link rel="canonical" href="([^"]+)"/)?.[1];
    const expected = `${host}/${name.replace(/index\.html$/, "")}`;
    assert.equal(canonical, expected, `Canonical address of ${name}`);
    canonicals.push(canonical);
  }
}

const styles = await readFile(resolve(root, "styles.css"), "utf8");
assert(/prefers-color-scheme:\s*dark/.test(styles), "Style the dark appearance");
assert(!/@import|url\(/i.test(styles), "The stylesheet loads nothing else");

assert.equal((await readFile(resolve(root, "CNAME"), "utf8")).trim(), new URL(host).hostname);
const sitemap = await readFile(resolve(root, "sitemap.xml"), "utf8");
for (const canonical of canonicals) {
  assert(sitemap.includes(`<loc>${canonical}</loc>`), `List ${canonical} in the sitemap`);
}

// Each paper's PDF on the site is the one in its paper folder.
for (const path of files.filter((file) => extname(file) === ".pdf")) {
  const parts = relative(root, path).split("/");
  assert(parts.length === 3 && parts[0] === "papers", `Unexpected PDF: ${relative(root, path)}`);
  const source = resolve(repo, "papers", parts[1], "paper", parts[2]);
  assert((await readFile(path)).equals(await readFile(source)), `${relative(root, path)} differs from ${relative(repo, source)}`);
}

console.log(`Website checks passed: ${pages.size} pages, local assets, links and anchors, accessibility markup, CSP, PDFs.`);
