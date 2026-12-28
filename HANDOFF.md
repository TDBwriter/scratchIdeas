# Handoff: image search + personal footprint audit

Notes from a planning session with Claude Code (2026-11-29). Nothing has been
built yet. To pick this up in a new session, say: "Read HANDOFF.md and continue."

> This repo is **public**. Do not commit names, emails, usernames, photos of
> yourself, or audit results here. Keep those in a private repo or local folder.

---

## 1. Visual search: "find more images like these"

Goal: give a folder of reference images, get back visually similar images from
the web (e.g. mood boards for story ideas like `primitiveWorldAtNight.md`,
`spaceNinjas.md`).

### Option A: similar style/mood (recommended for mood boards)
1. Put seed images in a folder (e.g. `refs/<idea-name>/`) or attach them in chat.
2. Claude looks at each image and writes search terms (subject, mood, palette,
   era, composition).
3. A script queries free image APIs: Openverse, Wikimedia Commons, Unsplash,
   Pexels, Flickr (Unsplash/Pexels need a free key).
4. Rank results by visual similarity to the seeds with CLIP embeddings; keep the
   top matches.
5. Output an HTML gallery: thumbnails, source links, license info.

No paid accounts needed; results come with clear licenses.

### Option B: true reverse image search (find this exact image elsewhere)
- Google Cloud Vision "web detection": similar images, pages using the image,
  best-guess label. Free monthly allowance; needs a Google Cloud key with billing.
- TinEye API, SerpApi (Google Lens engine): paid.
- Manual: Google Lens, Bing Visual Search, TinEye, Yandex.

Images found this way are mostly copyrighted: fine for private reference, not
for publishing.

**Open question:** which option (A, B, or both)?

---

## 2. Personal footprint audit (find mentions/images of yourself to scrub)

Limit: private profiles can't be found from outside. Recover them from your side
(see "Do yourself" below).

### Claude can run
- **Name searches:** full name + variations, nicknames, former names, combined
  with past cities, schools, employers. Collect hits into one report.
- **Username sweep:** Sherlock / Maigret check hundreds of sites per handle.
  Best way to find forgotten accounts.
- **Exact-photo search:** reverse search photos of yourself to find where those
  exact files appear.
- **Wayback Machine:** old/deleted profile pages.
- **People-search / data broker sites:** check the major ones, list opt-out
  links for each.

### Do yourself
- **Face search** (finds *different* photos of your face): PimEyes, FaceCheck.ID.
- **Forgotten/private accounts:** search your inbox for "welcome to",
  "confirm your email", "verify your account"; check your password manager;
  check "Sign in with Google/Apple/Facebook" connected-app lists.
- **Have I Been Pwned:** breaches show which sites had your email.
- **Google "Results about you":** request removal of results with your contact
  info; get alerts for new ones.
- **Optional paid removal services:** DeleteMe, Optery, Incogni (ongoing data
  broker opt-outs).

### Inputs needed to start (give in chat, NOT in this repo)
1. Full name + other names used
2. Usernames/handles, especially old ones
3. Cities lived in, schools, employers (to tell your results apart from
   other people with your name)
4. A few photos of yourself, ideally older ones
5. Which email addresses may be searched

Audit results go in a private location only (scratchpad, local folder, or a
private repo), never this public repo.
