# My website — how to update it

## Write a blog post

1. In `content/`, copy `_template-blog-post.md` and rename it `blog-YEAR-MONTH-topic.md`
   (for example `blog-2027-01-kenya-fieldwork.md`).
2. Change the lines at the top: `title`, `date`, `summary`, `tags`.
3. Write the post below. It appears on the Blog page and in "Latest news" by itself.

Pictures: put them in `assets/img/blog/`, then write
`![description](assets/img/blog/photo.jpg "Caption")`.

## Add a publication

1. Open `data/publications.py`.
2. Copy one block from `dict(` to `),` and paste it at the **top** of the list.
3. Change the values (title, authors, date, journal, DOI…). Use `""` for anything you don't have.

The paper gets its own page and appears on the Publications page and in "Latest news" by itself.

## Edit a page

| Page | File |
|---|---|
| Home ("About me") | `content/index.md` |
| Research | `content/research.md` — each `## heading` is one theme |
| CV | `content/cv.md` — one line per entry: `- 2024 :: **Job title**` |
| Outreach | `content/outreach.md` |
| Contact | `content/contact.md` |
| Name, links, Google description | `settings.py` |
| Photos and banner | `assets/img/` — replace the file, keep the same name |

## Markdown in 30 seconds

| Write | You get |
|---|---|
| `## Heading` | a section heading |
| `**bold**` · `*italics*` | **bold** · *italics* |
| `[text](https://link.org)` | a link |
| `- item` | a bullet list |
| empty line | a new paragraph |

Lines between `<!--` and `-->` are notes for you; they don't show on the website.

## Publish your changes

**From Terminal:**

```bash
cd ~/ammar/Vip_coding/personal_website
git pull
git add -A
git commit -m "What I changed"
git push
```

**Or on github.com:** open the file, click the pencil ✏️, edit, then **Commit changes**.

The website updates by itself in 1–2 minutes. If the **Actions** tab on GitHub shows a red ✗,
click it to see the error (often a missing quote or comma in `publications.py`).

To preview on your Mac before publishing: run `python3 build.py`, then open `_site/index.html`.
