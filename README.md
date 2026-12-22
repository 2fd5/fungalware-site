# fungalware.com

The Fungalware studio website: static pages with Moving Oasis, Under the Cap and downloadable press kits.
The source files contain placeholders for business details.

## Publishing

GitHub Pages is deployed by `.github/workflows/pages.yml` on pushes to
`main`. Keep the Pages source set to GitHub Actions. The custom domain
is fungalware.com and DNS is managed at Cloudflare.

Store the public controller details in the GitHub Actions secret
`SITE_BUSINESS_DETAILS` as a JSON object with three nonempty string fields,
`LEGAL_NAME`, `REGISTERED_ADDRESS` and `NIP`. Run the publishing workflow
again after updating it. The build inserts them into the exported privacy
notice only. Do not commit the rendered page or put personal details in
press kits. The deployed notice is public and requests no indexing.

Art: AI-generated key art and logo directed by the developer (see the Moving
Oasis repository's `assets/title/ART.md`).

`community/forum/<topic>/`: images linked from Steam forum posts
(`[img]https://fungalware.com/community/forum/...[/img]`); the forum takes links, not uploads.

## Studio games and press / December 2026

- Homepage: Moving Oasis and Under the Cap, trailers, clickable gameplay galleries.
- `press/`: individual factsheets, original screenshots, art, trailer downloads
  and complete ZIPs. All assets are local; no video hosting dependency.
- Under the Cap demo media is kept separate from full-game footage.
- Existing newsletter remains Moving Oasis-specific; do not repurpose its
  subscribers for a different game's campaign without the appropriate permission.

**Before publishing this branch:** verify the public Steam landing pages for
Moving Oasis (4529580), its demo (5557080), Under the Cap (5687430), and its
demo (5687490). Confirm that the Moving Oasis demo is playable and that Under
the Cap's demo status matches the copy; if only the base page is live, remove
the unavailable demo link until release. Check the latest trailers with Magic
and update release language before merge. Never publish a dated release claim
without confirmation. The newer Moving Oasis trailer is draft 4 (Dec 5);
Under the Cap uses the Nov 24 gameplay cut until an approved replacement exists.
Update the corresponding ZIP whenever its factsheet/assets change.

## Site languages

- English pages live at the existing URLs. Polish and Simplified Chinese use
  `/pl/` and `/zh-cn/`, with corresponding pages for each press kit.
- Edit the English HTML in place and the translations in `i18n/messages.tsv`,
  then run `python3 tools/localize.py` and commit the generated pages. GitHub
  Pages serves the committed HTML without a build step.
- The language links save an explicit choice on the device. On a first visit,
  the script uses Cloudflare's same-origin country response to choose Simplified
  Chinese in China and English elsewhere. The localized URLs also work directly.
- The Chinese Under the Cap kit has its own video and ZIP. Moving Oasis shares
  media and a ZIP across languages. Keep localized factsheets in the relevant ZIPs.
