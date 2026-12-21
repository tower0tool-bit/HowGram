# HowGram

An Android Telegram client project based on [exteraGram](https://github.com/exteraSquad/exteraGram), with a planned Pixel Materials visual direction.

> HowGram is an independent, unofficial modification. It is not affiliated with or endorsed by Telegram or the exteraGram authors.

## Current build approach

The repository contains the HowGram build overlay. The GitHub Actions workflow checks out the upstream exteraGram source (including its submodules), applies the HowGram package/app-name changes, and builds an ARM64 APK. This keeps upstream source attribution and notices intact.

### Required GitHub Actions secrets

Add these under **Settings → Secrets and variables → Actions**:

- `TELEGRAM_APP_ID` — your own API ID from https://my.telegram.org/apps
- `TELEGRAM_APP_HASH` — your own API hash from the same page

Never commit these values to the repository.

### Build

Open **Actions → Build HowGram APK → Run workflow**. The initial workflow builds the `lite` ARM64 debug variant and uploads the APK as an artifact.

## Attribution and licensing

HowGram is based on exteraGram, licensed under GPL-3.0-or-later with additional terms. Preserve upstream copyright notices and source-file attributions. The original project and its additional terms are available here:

- https://github.com/exteraSquad/exteraGram
- https://github.com/exteraSquad/exteraGram/blob/main/ADDITIONAL_TERMS.md

HowGram uses its own name and package identity; exteraGram names and logos are not used as HowGram branding.
