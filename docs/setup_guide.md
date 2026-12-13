# Setup Guide (beginner friendly)

Follow the parts in order. Parts 1 to 3 need no installation.

## Part 1: Add the files to GitHub

1. Unzip the package on your computer.
2. Open your repository on GitHub, then choose **Add file > Upload files**.
3. Open the unzipped folder, select everything inside it and drag it onto the page. Folders keep their structure.
4. Type the message `Add TPM knowledge hub and executive reporting` and click **Commit changes**.
5. Open the **Actions** tab and wait for a green check.

Files with the same name (`README.md`, `config.yaml` and the sample status report) are replaced.

## Part 2: Create the Confluence space

1. Create a free Atlassian account and a Confluence site. The Free plan covers up to 10 users and 2 GB of storage.
2. Create a space named **AI Software Program Management Hub**.
3. Do not put confidential information from any employer in it.

The Free plan does not allow anonymous access, so recruiters cannot open your space. Use screenshots to show it.

## Part 3: Build the five pages

Create **TPM Central Hub** first, then make the other four its child pages:

| Page | Copy from |
| --- | --- |
| TPM Central Hub | `confluence/sample-pages/01_tpm_central_hub.md` |
| TPM Operating Model and SOPs | `confluence/sample-pages/02_operating_model_sops.md` |
| New TPM Onboarding Guide | `confluence/sample-pages/03_new_tpm_onboarding.md` |
| Program Health and Risk Tracker | `confluence/sample-pages/04_program_health_risk_tracker.md` |
| Weekly Management Report | `confluence/sample-pages/05_weekly_management_report.md` |

For each page:

1. Open the file on GitHub, where it is shown formatted (not the **Raw** view).
2. Select the content below the main title, copy it, and paste it into the Confluence page.
3. Type the page title in Confluence's title box.
4. Check that the tables came through, then click **Publish**.

Make the pages your own:

- **Status labels:** type `/status`, choose a color and write Green, Yellow or Red.
- **Checklist:** on the onboarding page, replace the "Action Items" bullets. Type `[]` and a space before each one to make a checkbox.
- **Decisions:** type `<>` and a space to record a decision.
- **Links:** on the Central Hub, replace "Child page: ..." with real page links.
- **Wording:** edit anything you would explain differently. You should be able to defend every line.

To save a page as a reusable Confluence template, or to start a new program, copy the matching file in `confluence/templates/`.

## Part 4: Connect the Python report

### Option A: copy and paste (no installation)

Open `reports/executive_report_2026-12-13.md` on GitHub, copy the formatted report and paste it into the Weekly Management Report page. That completes a manual reporting workflow.

### Option B: publish with the script

You need Python 3.10 or newer. Download the repository (**Code > Download ZIP**), unzip it and open a terminal in that folder.

**1. Create the report and preview the upload**

```bash
pip install -r requirements.txt
python executive_report.py
python publish_to_confluence.py reports/executive_report_2026-12-13.md
```

Use `python3` instead of `python` if your computer requires it. The preview sends nothing.

**2. Create an API token**

1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Choose **Create API token with scopes**, set a short expiry, and pick Confluence.
3. Select `read:space:confluence`, `read:page:confluence` and `write:page:confluence`.
4. Copy the token. Never save it in the repository, a screenshot or a chat.

**3. Find your values**

- Cloud ID: open `https://YOURSITE.atlassian.net/_edge/tenant_info` while signed in.
- Space key: the text after `/spaces/` in your space's web address.

A token **with scopes** uses the `api.atlassian.com` address shown below. A token **without scopes** uses `https://YOURSITE.atlassian.net` instead.

**4. Set the values**

Mac or Linux:

```bash
export CONFLUENCE_BASE_URL="https://api.atlassian.com/ex/confluence/YOUR_CLOUD_ID"
export CONFLUENCE_EMAIL="you@example.com"
export CONFLUENCE_SPACE_KEY="YOUR_KEY"
```

Windows PowerShell:

```powershell
$env:CONFLUENCE_BASE_URL="https://api.atlassian.com/ex/confluence/YOUR_CLOUD_ID"
$env:CONFLUENCE_EMAIL="you@example.com"
$env:CONFLUENCE_SPACE_KEY="YOUR_KEY"
```

To put the report under the Central Hub, also set `CONFLUENCE_PARENT_ID` to the number after `/pages/` in the hub's web address.

**5. Publish**

```bash
python publish_to_confluence.py reports/executive_report_2026-12-13.md --publish
```

Paste your token when asked. The screen stays blank while you paste. Then press Enter.

The script creates a page named after the report. It does not overwrite your manual "Weekly Management Report" page.

### If something goes wrong

| Message | What to check |
| --- | --- |
| Error 401 | Email and token; a scoped token needs the `api.atlassian.com` address |
| Error 403 | Token scopes and your permission in the space |
| Error 404 | Space key, base URL and parent page ID |
| `No module named pandas` | Run `pip install -r requirements.txt` again |
| `python` not found | Try `python3`, or install Python from python.org |

## Part 5: Add screenshots

1. Take four screenshots: Central Hub, onboarding checklist, risk tracker and weekly report.
2. Hide your email address and account details.
3. Name them `01_central_hub.png`, `02_onboarding.png`, `03_risk_tracker.png` and `04_weekly_report.png`.
4. Upload them to `docs/screenshots/`.
5. In `README.md`, delete the `<!--` and `-->` lines around the Screenshots section.

## Weekly routine

1. Update the CSV files in `data/ai_program/`.
2. Change `week_start` and `week_end` in `config_ai_program.yaml`.
3. Run `python executive_report.py` and read the result.
4. Publish it.
5. Run `python -m pytest`. A few tests describe the original sample data, so update them if you change that data on purpose.

## Be ready to explain

- Why is the sample program Yellow and not Red?
- What would you do about the GPU capacity risk?
- Why does the performance baseline affect the code freeze?
- What would you automate next?
