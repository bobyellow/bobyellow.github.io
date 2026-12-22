# GIS Flow Lab

Publication and methods website for Professor Ran Tao, Wuhan University. The site is designed to run at **https://bobyellow.github.io/**.

## Review and deployment

This is a ready-to-upload static website. No Ruby, Jekyll, npm, hosting fee, or API service is required. Every publication and method is a real HTML page; JavaScript is used only for searching/filtering the publication list and copying citations.

1. Visit GitHub and create a new public repository named exactly `bobyellow.github.io` under the existing account. If a repository with that name already exists, review its contents before making any changes.
2. Upload *the contents* of this directory (not the containing directory) to the default branch. Preserve the `.nojekyll` file; it tells GitHub Pages to serve the prebuilt HTML.
3. In Settings → Pages, choose Deploy from a branch, the default branch, and /(root).
4. Confirm the deployment at https://bobyellow.github.io/ and test the publication links. Use GitHub Pages' normal build/deployment status to check the result.
5. In the GitHub profile settings, set the website field to the new Pages URL. Add links from the WHU and Google Sites faculty pages. Optionally use the profile README draft in `_source/profile-readme.md` in a **separate** public repository named `bobyellow`, after checking whether that repository already exists.

Do not overwrite or rename existing research repositories. No remote repository or settings have been modified by this package.

## Maintain the site

- `_source/catalog.tsv`: one line per publication, with fields separated by the pipe character. Columns: slug, year, research area, title, semicolon-separated authors, journal, DOI, volume/issue/pages, original English research summary, semicolon-separated keywords, GitHub repository slug, WHU attachment ID.
- `_source/methods.tsv`: short method guides; the last column lists related publication slugs.
- `_source/pdf-links.json`: mapping of WHU attachment IDs to observed attachment paths.
- `_source/abstracts.json`: English abstracts extracted from supplied PDFs, keyed by publication slug.
- `_source/build.py`: standard-library Python generator. From the repository folder run `python3 _source/build.py` to update all pages, metadata, crawler files and the standalone review copy. Upload or commit the generated HTML, source data, and assets.
- `assets/site.css`, `assets/site.js`: design and small client-side interactions.
- Use a stable slug: avoid renaming pages after deployment, because public and scholarly links may depend on these URLs.

The catalog contains 31 records: 25 from the earlier WHU catalog and six additional records identified in the supplied archive. There are 29 author abstracts extracted from the PDFs, with line wraps and typesetting artifacts cleaned; the 2021 handbook chapter has no separate abstract and the 2016 flowDBSCAN short paper was not included in the archive. The chapter appears as its own contribution and a PDF of only the author’s chapter. The complete edited handbook is not hosted. Titles and author lists were corrected from the provided title pages. The short English research summaries are separate from the author abstracts. Google Scholar remains linked for the broader record. Please review the extracted text and catalog before release.

## Add manuscript PDFs and abstracts

The author has confirmed public redistribution permission for the supplied versions. The package mirrors 29 article/short-paper PDFs unchanged and contains an extracted PDF of only the author’s chapter in the handbook. All 30 are linked directly and marked with citation_pdf_url. The 2016 flowDBSCAN short paper was not in the archive; its existing WHU link is retained. Original publishing notices are preserved. The full edited handbook is excluded.

For each manuscript you have permission to redistribute, place a searchable PDF at `papers/files/SLUG.pdf`, e.g. `papers/files/ggpr.pdf`. Use a permitted version and any required notice or DOI/Version of Record link. Verify it opens without a login or additional interaction. Run the generator. This enables a direct local PDF link and adds citation_pdf_url metadata and schema.org MediaObject encoding. Do not add publisher PDFs or manuscripts without confirming the relevant rights/sharing terms. 

To add or correct an abstract, populate `_source/abstracts.json` with the slug as key and the actual abstract as a string value. Rebuild. The paper page will retain the summary and display the approved author abstract separately. This is useful for discoverability even if PDF access is restricted.

## Search discoverability

The site includes crawlable static HTML, individual canonical paper and method URLs, scholarly citation meta tags, schema.org ScholarlyArticle and author information, sitemap.xml, robots.txt, DOI links, individual English research summaries, and an experimental llms.txt. The sitemap refers to the intended final GitHub Pages address. If the final URL changes, update SITE in the generator before rebuilding. Neither metadata nor accessibility guarantees indexing or citation by any search engine or AI system.

After publication, cross-link the profiles and submit the sitemap to a relevant webmaster console if you have access. 
