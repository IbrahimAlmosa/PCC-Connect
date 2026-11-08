# VOLUNTR Release 1

The completed 11-step Flask + SQLite working copy is archived at `previews/voluntr-release-1.zip.b64` on this branch. Download the file using GitHub's **Raw** button, then decode and test it in PowerShell:

```powershell
$encoded = Get-Content .\voluntr-release-1.zip.b64 -Raw
[IO.File]::WriteAllBytes('.\VOLUNTR-Release-1.zip', [Convert]::FromBase64String($encoded))
Expand-Archive .\VOLUNTR-Release-1.zip -DestinationPath .\VOLUNTR-Release-1
Set-Location .\VOLUNTR-Release-1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -t .
```

The recorded final local run was 160 tests, OK. Use the packaged README to run the local demo. The go-live checklist remains the source of deployment readiness; this repository branch does not publish to `main`.