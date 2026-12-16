# Mancherikalam Supermarket · Karukachal, Kottayam

**Website rebuild and GitHub Pages launch plan** · 16 December 2026

Rebuild the local BigBazar pack as a standalone store guide for **Mancherikalam Supermarket in Karukachal, Kottayam, Kerala**. A shopper on a phone should be able to check hours, find the entrance, browse departments and call the store.

| Decision | Plan |
| --- | --- |
| Confirmed by the owner | Separate supermarket, separate GitHub account, informational website in Karukachal. |
| Proposed repository | `<new-owner>/mancherikalam-supermarket`. The new account name is still open. |
| Expected [GitHub Pages project URL](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) | `https://<new-owner>.github.io/mancherikalam-supermarket/` under the default Pages domain. Use the actual URL reported by GitHub at deployment. |
| Existing websites | Leave [Jakee4488/mancherikalam](https://github.com/Jakee4488/mancherikalam), the family homepage, BigBazar, existing domains and DNS untouched. |
| Site architecture | One bilingual homepage, a privacy page and a self-contained 404 page. Keep plain HTML, CSS, JavaScript and the Python build tools. |

Keep the site informational. Remove the order and bulk quotation prompts, including the prefilled WhatsApp messages. Leave checkout, payments, order collection and live stock out of this release. Reassess hosting before adding a sales flow because [GitHub Pages limits commercial use](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits).

## What shoppers will see

| Position on the homepage | Content and behavior |
| --- | --- |
| Header | Supermarket name and English / മലയാളം selector. Short links to Departments, Hours and Visit. |
| First phone screen | **Mancherikalam Supermarket** · Karukachal, Kottayam. Show a recognizable landmark, compact weekly hours and two large buttons, **Get directions** and **Call store**. Keep these above the first large photo on narrow screens. |
| Storefront | One recent daylight photograph that shows the entrance from the road. Use a simple text wordmark if a suitable photo is unavailable. |
| Departments | A two-column grid on phones and four columns on desktop. Use a short label and an icon or verified photo for each department. No prices or stock promises. |
| Visit and contact | Full address with PIN, weekly schedule including Sunday, selectable phone number, directions link and optional tap-to-load map. Show **Ask on WhatsApp** only if staff confirm a monitored number. |
| Footer | Supermarket name, privacy link and verified public contact links. Keep Call and Directions within thumb reach on mobile without covering the final line of content. |

**Department shortlist for review.** The [existing supermarket draft](https://github.com/Jakee4488/mancherikalam/blob/main/supermarket/index.html) suggests fruit and vegetables, rice and grains, spices, cooking oils, snacks, beverages, household goods and personal care. Check these with the store before publishing. If only six are confirmed, show six.

**Design direction.** Start from the [family site's supermarket green](https://github.com/Jakee4488/mancherikalam/blob/main/assets/css/styles.css) on warm off-white. Use deep green `#1F5E24` for primary controls. Check against the supermarket sign before finalizing. Retain the existing language preference and readable Malayalam spacing. Extend the language choice to navigation, days, buttons, map labels and error messages. Have a Malayalam reader review the store name and copy on a phone.

## Content to collect

| Needed for launch | How to verify |
| --- | --- |
| English and Malayalam trading names, address, town, district, state, PIN and nearby landmark | Match the signboard and the store's confirmed address. |
| Public phone and directions URL | Check the number with staff. Open the map link on a phone and verify the pin lands at the supermarket entrance. |
| Weekly hours, including closure days and exceptions | Check every day with staff. Only combine Monday through Saturday if all six share a schedule. |
| Departments and privacy contact | Confirm which departments shoppers can visit and how they should contact the store. |

**Optional additions** include a storefront photo, shelf photos, logo, WhatsApp, social links, map embed, coordinates and verified registration details for display. Omit absent fields from the page and search metadata. Use a branded text graphic for link previews if photos are pending.

## How to reconfigure the base pack

### 1. Isolate the supermarket project

- [ ] Keep a local copy of the original pack for reference. The local `main` branch has no commits or remote. Make the first public commit from the cleaned supermarket files only. Exclude `.env`, `_preview/`, `_site/` and unused BigBazar assets.
- [ ] Replace the old repository, deployment and contact instructions in `README.md`. The repository named there already contains [two shops](https://github.com/Jakee4488/mancherikalam/blob/main/README.md). Never use its push command for this project.
- [ ] Remove the copied `big-bazaar/index.html` redirect from the new site and its entries in `tools/check-site.py` and `tools/set-domain.py`. A new supermarket URL has no BigBazar links to redirect. Leave the existing family repository's routes intact.

### 2. Rebuild the storefront

| File | Change |
| --- | --- |
| `index.html` | Replace the signboard, warehouse introduction, 50 kg rice claims, frozen-food feature, brand lists and catering section with the layout above. Update both languages, skip link, anchors, hidden labels, map title, image descriptions and footer. |
| `assets/css/styles.css` | Adapt the existing responsive grid, light and dark themes, focus styles and 48 px tap targets. Test the longer supermarket name and Malayalam text. |
| `assets/js/main.js` | Keep language switching, mobile navigation and the optional map. Build working phone and directions links into HTML so they work without JavaScript. Remove order and quote logic. Give the optional WhatsApp link a neutral greeting in the selected language. |
| `assets/img/` | Review all 51 assets. The current `og-image.jpg` visibly says BIGBAZAR. Replace it with a 1200 × 630 supermarket graphic, update the favicon and touch icon, and omit warehouse, sign and gallery photos from the new repository. |
| `privacy.html` | Write a brief notice about the actual site, including [GitHub Pages logging](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection), language storage and any external services used. The old page describes a separate messaging desk, database, backups and retention periods. Remove those claims and the inherited email. |
| `404.html` | Give a short bilingual error message and a Home link that returns to the supermarket even from a deeply nested missing URL. |

### 3. Configure store details once

The baseline checker passed four pages and reported 32 placeholder matches. Two are comments and 30 are actual substitutions. The current deploy checks source files before filling them, so it can publish unresolved details. Make the final generated pages the release test.

- [ ] Switch `BB_*` to `SM_*` together in the templates, `site.env.example`, `tools/apply-env.py`, tests and workflow. Update the token matcher too. Remove the sample number, coordinates, address and hours from the example values. Use fictional data only in isolated tests.
- [ ] Use one set of public inputs for phone, address, PIN, map link and schedule. Keep Karukachal, Kottayam and Kerala in one store profile. Generate the address, hours, call links and search data from the same values. Set optional fields only when confirmed.
- [ ] Treat missing required fields, malformed phone numbers, invalid hours and unusable map URLs as build failures. Remove entire optional rows, links and structured-data properties when absent. A missing map embed must leave the plain directions link usable.
- [ ] Use [GroceryStore](https://schema.org/GroceryStore) in the homepage JSON-LD and add it to the checker's supported types. Remove the wholesale classification and old alternate name. Set the title to **Mancherikalam Supermarket in Karukachal, Kottayam | Hours & Directions**. Match the visible store details in search results and link previews.

### 4. Publish through the new account

1. Create an empty `mancherikalam-supermarket` repository under the chosen account when implementation begins. Confirm its owner and the local remote before the first push. Use a public repository if using GitHub Free. Keep any credentials out of the site and repository.
2. Remove the inherited `CNAME` for `mancherikalambigbazar.in` from the new project. Replace `mancherikalam.com` in metadata, `sitemap.xml` and `robots.txt`. No DNS changes are required for the default URL. A [custom Actions deployment ignores CNAME](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site), so check the Pages setting itself.
3. Set **Settings → Pages → Source → GitHub Actions** using [GitHub's publishing instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site). Add verified public store values in **Settings → Secrets and variables → Actions → Variables**. Start with a manual release so the first push cannot publish an unfinished site.
4. In `.github/workflows/deploy.yml`, use [configure-pages outputs](https://github.com/actions/configure-pages/blob/v5/action.yml) for the actual base URL and path. Adapt `tools/set-domain.py` to update only staged files. Use the base URL for canonical links, social images, JSON-LD and sitemap entries. Use the base path for the 404 Home link. Keep internal links and assets relative.
5. Use one staging routine for preview and CI. Copy only the three HTML pages, approved assets, sitemap, robots file and `.nojekyll`. Fill the store data, validate `_site/`, then [upload and deploy that checked folder](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages). Run checks on pull requests. Allow deployments from `main` only, with manual redeploy for variable changes.

## Launch checklist

- [ ] **Store accuracy** · Staff verify the sign, pin, phone, weekly hours, departments and Malayalam. The first screen shows the town and both primary actions without opening a menu.
- [ ] **Build checks** · Missing required data stops deployment. A build with only required values succeeds. Scan generated HTML, scripts, XML, CSS and SVG for unresolved tokens, example data, BigBazar variants in both languages, Changanassery and inherited domains. Inspect image content separately.
- [ ] **Phone and desktop** · Test at 360, 390, 768 and 1440 px, with both languages, keyboard navigation, 200% zoom, light and dark mode. Check for clipped Malayalam and overlapping buttons. Confirm the address, phone and hours are usable with scripts disabled.
- [ ] **Navigation** · Serve a preview under `/mancherikalam-supermarket/`. Test section links, CSS, images, privacy, and a nested missing URL. On the deployed site confirm the 404 returns to the supermarket and the map opens the right entrance. Check the dialer and optional WhatsApp recipient without placing a call or sending a message.
- [ ] **Sharing** · Open the deployed HTTPS URL. Verify the title, social image, canonical URL, sitemap and structured data all identify the same store. Check the site on a mobile connection and defer below-the-fold images and the optional map.
- [ ] **Maintenance** · Record the working release and confirmed public settings. For an hours or phone change, update the variable, rerun the workflow and check the live page. To roll back, restore the last working code and any changed variables, then redeploy.

**After launch** · If the family site's supermarket page is publicly accessible, propose linking it to the verified new address in a separate change. No changes to the family site are part of this rebuild.
