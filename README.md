# My website — how it works, how to update it, how to publish it

## How it works (in one minute)

You edit simple files. A small script (`build.py`) turns them into the finished website:
an English website with all the tags search engines need. Visitors can read it in other
languages with the "Translate" button (Google Translate).

**You don't need to run the script yourself:** once the site is on GitHub, GitHub runs it
automatically every time you upload or edit a file. The site updates 1–2 minutes later.

```
settings.py              ← your name, title, links, website address, optional services
content/                 ← the text of each page
  index.html               home page ("About me")
  research.html, cv.html, outreach.html, contact.html, legal.html
  blog-*.html              one file per blog post
  _template-blog-post.html copy this to write a new post
data/publications.py     ← your papers (the publication pages are made from this)
assets/                  ← photo, banner, fonts, style
build.py                 ← the script (no need to touch)
.github/workflows/       ← tells GitHub to run the script (no need to touch)
_site/                   ← the finished website, made by the script (don't edit, it's recreated)
```

## Where to change things

| I want to… | Open | What to do |
|---|---|---|
| Change name, title, institute, profile links | `settings.py` | Edit the text between quotes. Empty link `""` = hidden |
| Set the website address (needed for Google) | `settings.py` | `SITE_URL` — your GitHub address now, your domain later |
| Edit "About me" | `content/index.html` | Edit the text. The Field → Lab → Code figure is the `<figure>` block |
| Edit Research / CV / Outreach / Contact | `content/….html` | Copy a block to add one. Each file has a note |
| **Add a paper** | `data/publications.py` | Copy one `dict( … ),` block to the top and change it. Its page, list entry and Google Scholar tags are made for you |
| **Write a blog post** | `content/_template-blog-post.html` | Copy it, rename it `blog-YEAR-MONTH-topic.html`, fill the lines at the top, write. It appears on the Blog page by itself, newest first |
| Pictures in a post | `assets/img/blog/` | Put the picture there and write its name in `src="…"` |
| Share a paper's PDF | `assets/papers/` | Only if you're allowed (e.g. preprints, open-access). Then fill `pdf=` in `publications.py` |
| CV | `content/cv.html` | The CV is a web page only (no PDF), with no birthday or phone number |
| Photo / banner | `assets/img/` | Replace the file, keep the same name |
| Main colour | `assets/css/style.css` | `--accent` at the top |

## See the site on your computer

In a terminal, in this folder:

```bash
python3 build.py
```

Then double-click `_site/index.html`.

## Publish on GitHub Pages (first time)

1. Install **GitHub Desktop** (https://desktop.github.com) and sign in with your GitHub account.
   It's the easiest way: it uploads everything, including the hidden `.github` folder.
2. GitHub Desktop → **File → Add local repository** → choose this folder →
   it offers to **create a repository** → accept.
3. Name it exactly **`YOUR-USERNAME.github.io`**, leave "Keep this code private" **unticked**, then
   **Publish repository**.
4. On github.com, open the repository → **Settings → Pages** →
   under "Build and deployment", **Source: GitHub Actions**.
5. Open the **Actions** tab: you'll see "Build and publish website" running. When it turns green,
   your site is live at `https://YOUR-USERNAME.github.io`.
6. In `settings.py`, check that `SITE_URL` is exactly that address, then publish again.

(Without GitHub Desktop: on github.com create the repository, then **Add file → Upload files** and drag
everything in. On a Mac, press **Cmd + Shift + .** in Finder to see the hidden `.github` folder; it must be uploaded too.)

## Update the site later

- **Small edit:** on github.com, open the file, click the pencil ✏️, edit, **Commit changes**.
- **On your computer:** edit the files, then in GitHub Desktop write a short summary and click
  **Commit to main**, then **Push origin**.

Either way, the site rebuilds by itself in 1–2 minutes (watch the **Actions** tab).
If the Actions tab shows a red ✗, click it to read the error (often a missing quote or comma in
`settings.py` or `publications.py`).

## Get found on Google (do this once the site is online)

1. **Google Search Console** — https://search.google.com/search-console
   - Add property → **URL prefix** → your site address.
   - Choose the **HTML tag** method, copy only the code inside `content="…"`,
     paste it in `settings.py` as `GOOGLE_SITE_VERIFICATION`, publish, wait 2 minutes, click **Verify**.
   - Left menu → **Sitemaps** → type `sitemap.xml` → **Submit**.
2. **Bing Webmaster Tools** — https://www.bing.com/webmasters — sign in and choose
   **Import from Google Search Console** (one click).
3. **Link to your site from everywhere:** your IRD/PHIM staff page (ask your lab), Google Scholar profile
   (Edit → Homepage), ORCID, LinkedIn, ResearchGate, GitHub, YouTube channel description, email signature.
   Always use the same name: **Ammar Abdalrahem**.
4. **Write blog posts** now and then, in plain words, using the terms people search for
   (e.g. "poplar rust", "rice blast", "Nanopore metagenomics").

Google Scholar finds the paper pages by itself; it can take a few weeks.

## Your own domain (later)

1. Buy a domain (OVH, Gandi, Namecheap, Cloudflare…), e.g. `ammarabdalrahem.com`.
2. GitHub → **Settings → Pages → Custom domain** → type `www.ammarabdalrahem.com` → Save →
   tick **Enforce HTTPS** when it becomes available.
3. At the domain seller, add DNS records:
   - `CNAME` record: `www` → `YOUR-USERNAME.github.io`
   - `A` records for `@` → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
4. In `settings.py`, change `SITE_URL` to `https://www.ammarabdalrahem.com` and publish.
5. In Google Search Console, add the new address too (Settings → Change of address helps).

Check GitHub's guide in case the DNS numbers change:
https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site

## Optional services (all in `settings.py`)

- **Contact form that sends messages directly:** free account at https://formspree.io → new form →
  paste its ID in `FORMSPREE_ID`. Until then, the form opens the visitor's email app.
- **Visitor statistics without cookies:** free account at https://www.goatcounter.com → put your code in
  `GOATCOUNTER`. The legal page updates itself to mention it.

## What's built in for search engines

Canonical addresses · titles and descriptions
on every page · link previews (Open Graph / Twitter cards, with a preview image) ·
structured data for you (Person), the site, each paper (ScholarlyArticle) and each post (BlogPosting) ·
Google Scholar tags on each paper page · `sitemap.xml` · `robots.txt` · an RSS feed for the blog ·
email addresses hidden from spam robots · font served from the site (no Google request) · legal notice page.
