# VOLUNTR Step 11 test snapshot

This branch contains the complete local working slice through Step 11, as a ZIP encoded in Base64 at `previews/voluntr-step11-preview.zip.b64`. This file is not on `main`.

Download the .b64 file using GitHub's **Raw** button, then decode it in PowerShell:

```powershell
$encoded = Get-Content .\voluntr-step11-preview.zip.b64 -Raw
[IO.File]::WriteAllBytes('.\VOLUNTR-Step11.zip', [Convert]::FromBase64String($encoded))
Expand-Archive .\VOLUNTR-Step11.zip -DestinationPath .\VOLUNTR-Step11
Set-Location .\VOLUNTR-Step11
python -m pip install -r requirements.txt
python -m unittest discover -s tests -t .
```

The full suite ran **160 tests in 269.624 seconds and finished OK** on the developer machine. The package includes source, tests, the specification and handoff documents. Some non-fatal ResourceWarnings and an intentional fake-mail failure log appeared.

To run the local demo, copy `.env.example` to `.env`, keep development settings, then follow the README. The small seed data is fictional. The full performance dataset and live-host checks are not included. Do not use this snapshot for real volunteer data or production deployment.