# Mancherikalam Supermarket

A bilingual store guide for Karukachal, Kottayam. Open [index.html](index.html) for the offline design preview. The eight default departments are suggestions. The sample uses a Maps search until an exact pin is supplied.

## Configure the store

Copy [site.env.example](site.env.example) to `.env` locally. Enter UTF-8 values on a single line per variable. Real environment values take priority. All values used by the site are public. Keep credentials out of these fields.

| Variable | Value | Release |
| --- | --- | --- |
| SM_STREET_ADDRESS | Street and nearby landmark | Required |
| SM_PINCODE | Six-digit Indian PIN | Required |
| SM_PHONE | Ten digits including area code, optional +91 | Required |
| SM_MAPS_LINK | Google Maps HTTPS share link to the entrance | Required |
| SM_HOURS | Seven comma-separated entries, Monday through Sunday. Use 24-hour HH:MM-HH:MM or closed | Required |
| SM_DEPARTMENTS | Semicolon-separated entries. Each entry contains an icon, English and Malayalam separated by vertical bars. See the example file | Required |
| SM_WHATSAPP | Indian mobile for enquiries | Optional |
| SM_NAME, SM_NAME_ML | Store name in each language | Defaults to Mancherikalam Supermarket |
| SM_TOWN, SM_DISTRICT, SM_STATE | Postal locality | Defaults to Karukachal, Kottayam, Kerala |
| SM_LOCALITY_ML | Malayalam town and district | Defaults to കറുകച്ചാൽ, കോട്ടയം |

## Preview and test

Run from the project root with Python 3.12. No third-party Python packages are required.

```powershell
python tools/build.py
python -m http.server 8000 --bind 127.0.0.1 --directory _preview
```

Open http://127.0.0.1:8000/ and check both languages. Rebuild after changing values. A preview can omit details and is marked noindex. The preview at the repository root is generated with `python tools/build.py --sample`, which ignores local and process settings. Edit the templates in `tools/build.py` and refresh this sample when the design changes.

Run `python tools/test_build.py` to test release validation with isolated example values. The build also runs `tools/check-site.py` against its output.

## GitHub Pages

1. Use a new repository under the supermarket's GitHub account. The suggested repository name is `mancherikalam-supermarket`. Review staged files before the first commit. Original warehouse photos remain on disk and must be excluded from a public repository if they are private.
2. Under **Settings → Pages** select **GitHub Actions**. Leave the custom domain blank for the default project URL.
3. Under **Settings → Secrets and variables → Actions → Variables**, add the SM_ variables above. Enter the values directly, without shell quotes. The release ignores local .env files.
4. Run **Actions → Supermarket Pages → Run workflow** on main. Pushes and pull requests run checks only. Repeat the manual release after changing repository variables.
5. Check the HTTPS address shown by the workflow, both languages, the Maps destination, the dialer and a missing URL. Confirm departments and the Malayalam wording with staff before sharing.

The workflow obtains the base URL from Pages and publishes only the generated `_site` folder. It includes the three pages, robots file, sitemap, CSS, JS, .nojekyll and the supermarket logo and 12 photographs in `assets/img/store/`. The inherited warehouse photos are excluded. The photo list and bilingual captions are in `tools/build.py`. To roll back, restore the previous code and variable values and rerun the workflow.
