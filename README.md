# My website — how it works, how to update it, how to publish it

## How it works (in one minute)

You edit simple files. A small script (`build.py`) turns them into the finished website:
an English website with all the tags search engines need. Visitors can read it in other
languages with the "Translate" button (Google Translate).

**You don't need to run the script yourself:** once the site is on GitHub, GitHub runs it
automatically every time you upload or edit a file. The site updates 1–2 minutes later.

```
settings.py              ← your name, title, links, website address, optional services
content/                 ← the text of each page, written in Markdown (.md)
  index.md                 home page ("About me")
  research.md, cv.md, outreach.md, contact.md, legal.md
  blog-*.md                one file per blog post
  _template-blog-post.md   copy this to write a new post
vendor/                  ← the Markdown converter (no need to touch or install)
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
| Edit "About me" | `content/index.md` | Edit the text. The Field → Lab → Code figure is the `<figure>` block — leave it as it is |
| Add a research theme or outreach activity | `content/research.md`, `content/outreach.md` | Copy one `## heading` with its lines. The first line under the heading (dates, place) is shown in grey |
| Add a CV line | `content/cv.md` | Copy a line like `- 2024 :: **Visiting Researcher**` |
| **Add a paper** | `data/publications.py` | Copy one `dict( … ),` block to the top and change it. Its page, list entry and Google Scholar tags are made for you |
| **Write a blog post** | `content/_template-blog-post.md` | Copy it, rename it `blog-YEAR-MONTH-topic.md`, fill the lines at the top, write. It appears on the Blog page and in "Latest news" by itself, newest first |
| Pictures in a post | `assets/img/blog/` | Put the picture there, then write `![description](assets/img/blog/picture.jpg "Caption")` |
| Share a paper's PDF | `assets/papers/` | Only if you're allowed (e.g. preprints, open-access). Then fill `pdf=` in `publications.py` |
| Number of items in "Latest news" | `settings.py` | `NEWS_COUNT` |
| Photo / banner | `assets/img/` | Replace the file, keep the same name |
| Main colour | `assets/css/style.css` | `--accent` at the top |

## Writing in Markdown (cheat sheet)

Each page starts with a short header between two `---` lines (title, description; for posts also
date, summary, tags). Below it, write normal text:

| You write | You get |
|---|---|
| `# Page title` | The big title of the page (one per page). The paragraph right under it is the bigger intro line |
| `## Section` | A section heading |
| `**bold**` | **bold** |
| `*italics*` | *italics* (use it for species names) |
| `[text](https://link.org)` | a link · to another page of the site: `[Research](research.html)` |
| `- item` | a bullet list · `1. item` for a numbered list |
| `> text` | a highlighted quote |
| `![description](assets/img/blog/photo.jpg "Caption")` | a picture with a caption under it |
| `| A | B |` lines | a table (see the blog template) |

- Leave an **empty line** between paragraphs. A single line break inside a paragraph becomes a line break on the page.
- Lines between `<!--` and `-->` are notes for you; they are not shown on the website.
- You can still write HTML inside a Markdown file when you need something special.

## Write a blog post from your browser (no Terminal needed)

1. On github.com, open your repository → the `content` folder → open `_template-blog-post.md` and copy its text.
2. Go back to `content` → **Add file → Create new file**.
3. Name it `blog-YEAR-MONTH-topic.md` (for example `blog-2027-01-kenya-fieldwork.md`) and paste the text.
4. Change the lines at the top (title, date, summary, tags) and write your post.
5. Click **Commit changes**. The post is online 1–2 minutes later.

To add a picture: open `assets/img/blog` → **Add file → Upload files**, then use it in the post as shown above.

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
- **On your computer (Terminal):** edit the files, then:

  ```bash
  cd ~/ammar/Vip_coding/personal_website
  git pull                      # first, get any changes you made on github.com
  git add .
  git commit -m "What I changed"
  git push
  ```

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
