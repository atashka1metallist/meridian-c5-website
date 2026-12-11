# Publishing meridianc5.com

This folder holds what you need:

| Item | What it is |
|---|---|
| `meridian-c5-site.zip` | The whole site, with `index.html` at the top level. Not stored in the repository: you create it in Step 1. |
| `../meridian-c5-website/` | The built site, unpacked. It is generated: edit `site-src/` and `content/` instead (see the README). |

The site is plain HTML, CSS and one small script. Insights and updates are Markdown files in `content/insights/`; a Python script turns them into pages. There is no database. The contact form is delivered by FormSubmit (Step 2b), which works the same on GitHub Pages and on Netlify.

## How the pieces fit

Squarespace cannot host these files: it has no file upload for a site built elsewhere. Its help center instead describes [pointing a Squarespace domain to another site](https://support.squarespace.com/hc/en-us/articles/215744668-Point-a-Squarespace-domain-to-another-site). So:

- **The domain stays at Squarespace.** You keep paying for and managing it there.
- **The files live on Netlify**, a static host with a free plan and drag-and-drop upload.
- **Email stays on Google.** You do not touch the mail records.

What the domain looked like on 9 December 2026 (public DNS lookup):

| Record | Value today | What you do |
|---|---|---|
| Nameservers | `nsb1`–`nsb4.squarespacedns.com` | Leave as they are |
| A (`@`) | four Squarespace addresses (198.49.23.x, 198.185.159.x) | Replace (Step 4) |
| CNAME (`www`) | Squarespace | Replace (Step 4) |
| MX | `smtp.google.com`, priority 1 | **Do not change.** This is your Google email. |
| TXT | Google verification, SPF and similar | **Do not change.** |

---

## Step 1. Build the zip, unzip and look

1. Run `pip install -r requirements.txt`, then `python -X utf8 tools/package_site.py meridian-c5-deploy/meridian-c5-site.zip`. It rebuilds the site and checks every link.
2. Unzip `meridian-c5-site.zip` into a new folder, for example `meridian-c5-site`. `index.html` must be directly inside it, not one level down.
3. Double-click `index.html` and click through the pages.

## Step 2. Put the site on Netlify

1. Go to **app.netlify.com/drop**.
2. Drag the unzipped **folder** onto the drop zone. The site goes live in a few seconds at an address like `brave-curie-12345.netlify.app`.
3. Create a Netlify account when it offers to keep the site. Use a company mailbox, not a personal one, so that the firm owns the site. Without an account the dropped site is temporary.
4. Open the `…netlify.app` address and check every page.

## Step 2b. Activate the contact form (once)

The Contact Us form sends inquiries to info@meridianc5.com through FormSubmit (formsubmit.co), a free form-delivery service. It needs no account and no password, and nothing secret is stored in the repository. Until it is activated, the form tells visitors their message could not be sent and points them to the email address; it never shows a false "Thank you".

1. On the live site (or the GitHub Pages preview), send one inquiry from the Contact Us page.
2. FormSubmit emails info@meridianc5.com a message with an **Activate Form** button. Click it from that mailbox.
3. Send a second test inquiry. The page now says "Thank you", and the inquiry arrives at info@meridianc5.com as a table.
4. Optional, recommended: FormSubmit's confirmation email also gives a random alias. Replace `info@meridianc5.com` in `data-endpoint` in `site-src/pages/contacts.html` with that alias, so the address in the page source is not harvested by spam bots. Rebuild afterwards.

Spam protection: a hidden honeypot field (submissions that fill it are dropped), field validation and length limits. FormSubmit keeps submissions for 30 days. If spam becomes a problem, FormSubmit's `_blacklist` field or a move to a service with an account (for example Formspree) are the next steps.

## Step 3. Add the domain in Netlify

1. In Netlify open the site, then **Domain management**.
2. Choose **Add a domain** and enter `meridianc5.com`. Confirm that you own it.
3. Netlify lists `meridianc5.com` and `www.meridianc5.com`, both marked **Pending DNS verification**. Click that label: it shows the exact records Netlify wants. They should match Step 4. If they differ, use Netlify's values.
4. Keep `meridianc5.com` (without www) as the primary domain. The pages declare that address to Google.

Menu names in Netlify change from time to time; the wording above may differ slightly.

## Step 4. Point the domain from Squarespace

First take a screenshot of the current DNS page. It is your way back (see "Going back").

1. Go to **account.squarespace.com/domains** and click **meridianc5.com**.
2. Click **DNS**, then **DNS settings**.
3. In the **Squarespace Defaults** section, click the red trash can and confirm. The domain cannot point elsewhere while these defaults exist.
   - Delete **only** this section. Leave the Google Workspace section (the MX record) and every TXT record alone.
4. Scroll to **Custom Records** and click **Add Record**. Add these two:

| Type | Name | Data |
|---|---|---|
| A | `@` | `75.2.60.5` |
| CNAME | `www` | your Netlify address, for example `brave-curie-12345.netlify.app` |

5. Click **Save**.

`75.2.60.5` is Netlify's load balancer, taken from [Netlify's external DNS guide](https://docs.netlify.com/manage/domains/configure-domains/configure-external-dns/). Squarespace says changes can take 24 to 48 hours; in practice it is often under an hour.

## Step 5. HTTPS

Do nothing. When Netlify sees the new records it issues a free Let's Encrypt certificate by itself and renews it. Under **Domain management → HTTPS** the status changes to show a certificate. If it has not after a day, click **Verify DNS configuration** there.

## Step 6. Check

Open a private browser window and test:

- `https://meridianc5.com` opens the home page with a padlock.
- `http://meridianc5.com` and `https://www.meridianc5.com` both forward to `https://meridianc5.com`.
- Every page opens from the menu, on a phone as well.
- `https://meridianc5.com/about.html` opens the About page. If Netlify shortens the address to `/about`, that is fine: both forms reach the same page.
- Send a test from the Contact Us form: the page says "Thank you" and the inquiry reaches info@meridianc5.com (after Step 2b).
- `/about.html`, `/opportunities.html` and `/news.html` forward to Our Team, Our Services and Insights & Updates.
- A wrong address such as `https://meridianc5.com/xyz` shows the "This page does not exist" page.
- **Email still works:** send a message to info@meridianc5.com from an outside mailbox and reply to it.

Optional: add the site to Google Search Console as a Domain property and submit `https://meridianc5.com/sitemap.xml`.

## Step 7. Updating the site later

1. Add or edit a Markdown file in `content/insights/` (or a page in `site-src/`). In GitHub's web editor this needs no Python: the "Build site" action rebuilds the pages and the preview within a few minutes.
2. Build the zip again (Step 1).
3. In Netlify open the site, go to **Deploys**, and drag the unzipped folder onto the drop zone at the bottom of the page. Earlier versions stay listed there, and you can publish any of them again.

Later, Netlify can instead be connected to the GitHub repository (**Site configuration → Build & deploy → Link repository**, publish directory `meridian-c5-website`, no build command), so every approved change goes live without a zip.

---

## Troubleshooting

| What you see | Likely cause | What to do |
|---|---|---|
| The domain still shows a Squarespace page | DNS has not spread yet, or the Squarespace Defaults were not deleted | Wait up to 48 hours. In Squarespace DNS settings, check that the Defaults section is gone and the two custom records exist. |
| "This site can't be reached" / `DNS_PROBE_FINISHED_NXDOMAIN` | The Defaults were deleted but the A record is missing or mistyped | Add the A record `@` → `75.2.60.5`. |
| Netlify shows "Page not found" on the home page | A folder inside a folder was uploaded | Upload the folder that directly contains `index.html`. |
| "Not secure" or a certificate warning | The certificate has not been issued yet | Wait an hour after DNS works, then use **Verify DNS configuration** in Netlify's HTTPS section. |
| `www` works but the bare domain does not, or the reverse | One of the two records is missing | Check both rows of the Step 4 table. |
| Nothing changes after 48 hours | DNSSEC together with custom nameservers | In Squarespace: turn DNSSEC off, reset nameservers to Squarespace, turn DNSSEC on again, then repeat Step 4. |
| Email to info@ stopped arriving | The MX record was removed | In Squarespace DNS settings add the Google Workspace preset again (one MX record: `smtp.google.com`, priority 1). |
| Squarespace will not accept the CNAME | The data has `https://` or a trailing `/` | Enter only the host name, like `brave-curie-12345.netlify.app`. |
| The page looks unstyled | The `assets` folder was not uploaded | Upload the whole folder again. |
| The form says "could not be sent" | FormSubmit is not activated yet | Do Step 2b. Check the spam folder of info@ for the activation email. |
| Activated, but inquiries do not arrive | Filtered as spam by the mailbox | Mark FormSubmit messages as "not spam" in Google Workspace. |
| Old version still shows after an update | Browser cache | Reload with Ctrl+F5, or test in a private window. |

## Going back

To return the domain to Squarespace: delete the two custom records from Step 4 and add the **Squarespace Defaults** preset again in DNS settings. Email is not affected either way.

## Before you publish

These are decisions for the partners, not technical steps:

- The partner biographies and portraits are cleared for publication.
- A lawyer has read the privacy and legal notice (`site-src/pages/privacy.html`) and the footer disclaimer.
- Office locations are not shown anywhere. Add them back only for places with an established presence.
- The LinkedIn company page (linkedin.com/company/meridianc5) is the firm's own, verified page.

## Notes

- Fonts (Manrope, Source Serif 4) load from Google Fonts. If you prefer no third-party requests, they can be self-hosted later.
- The site is English only.
- There is no analytics and no cookie banner, because the site sets no cookies.
- Russian or Kazakh versions can be added later as a second set of page sources under `site-src/` without changing the design.
