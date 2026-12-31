# SonoDesk

**An offline-first Windows pilot for ultrasound worksheet transcription and radiology audit logs.** Review a draft beside the original worksheet, approve each audit entry, and export monthly totals. Inference runs on a local Ollama server. No cloud API key is required.

> **Use synthetic data only.** Not clinically validated. Tested on macOS; native Windows installation, clipboard monitoring, focus handling and network isolation have not been verified. This is not a diagnostic tool or an endorsed CPD submission system.

[UI preview](#ui-preview) · [Quick start](#quick-start) · [Walkthrough](#walkthrough) · [Testing](#testing) · [Licensing](#licensing)

## UI preview

**Design concept, not the current Windows build.** Open [index.html](docs/preview/index.html) locally after downloading the repository. Use the arrow to enter, the sidebar to switch screens and the sun or moon to change themes. No password is needed. Data is synthetic; processing and export controls are inactive.

| Workflow | Light | Dark |
| --- | --- | --- |
| 1. Sign in | ![Sign in, light](docs/preview/login.png) | ![Sign in, dark](docs/preview/login-dark.png) |
| 2. Review worksheet and draft | ![Review worksheet and draft, light](docs/preview/report.png) | ![Review worksheet and draft, dark](docs/preview/report-dark.png) |
| 3. Audit monthly activity | ![Audit monthly activity, light](docs/preview/audit.png) | ![Audit monthly activity, dark](docs/preview/audit-dark.png) |
| 4. Reconcile imports | ![Reconcile imports, light](docs/preview/history.png) | ![Reconcile imports, dark](docs/preview/history-dark.png) |

Preview assets: [Mona Sans](docs/preview/Mona-LICENSE.txt) and [Lucide](docs/preview/Lucide-LICENSE.txt). See the [current app walkthrough](#walkthrough) for working features.

## Quick start

Use Windows 11 x64, Python 3.12 and [Ollama](https://ollama.com/download). Run these PowerShell commands from the repository root. Initial dependency and model downloads need internet access. Check the [model license](LFM-LICENSE) before downloading.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:OLLAMA_HOST = "127.0.0.1:11538"
$env:OLLAMA_NO_CLOUD = "1"
ollama serve
~~~

In a second PowerShell window in the same directory:

~~~powershell
$env:OLLAMA_HOST = "127.0.0.1:11538"
ollama pull lfm3-vl:2b-q4_K_M
.\.venv\Scripts\python.exe app.py
~~~

For optional English voice notes, run `python scripts/voice_assets.py` once before going offline. It fetches the pinned TinyASR runtime and models and checks their digests. Use mono PCM16 WAV files at 16 kHz, up to two minutes.

## Walkthrough

Screenshots show the actual Qt interface on macOS with synthetic data. Examples illustrate different batches. Hover over an icon for its action. Use the sun or moon to switch themes.

### 1. Set up local access

Create a password of at least 12 characters. Lock manually with the padlock or let the app lock after five minutes of inactivity.

![First launch with two empty password fields](docs/screenshots/01-access.png)

### 2. Review a worksheet

Choose **Reports → plus** and open the [sample worksheet](examples/worksheet.png). Check the right and left measurements against the image. Edit any mistakes and save the reviewed PDF. For Windows testing use a blank Notepad document, not a real clinical system. Confirm the destination before paste.

![Sample renal worksheet with an editable draft](docs/screenshots/02-report.png)

### 3. Import reports

Choose **Audit → plus** to select text PDFs. Try the [dummy report](examples/example-report.pdf), or use a reviewed PDF from step 2. Drafts and unsupported layouts are not accepted.

![Audit workspace with monthly totals, search and import controls](docs/screenshots/03-audit.png)

### 4. Check the filtered text

The app removes expected header fields before local inference. Inspect the remaining text. If identifiers remain, decline the import. Pattern matching cannot guarantee anonymization.

![Review text before allowing local processing](docs/screenshots/04-privacy.png)

### 5. Approve the audit row

Check the date, modality, region and documentation flags. A checkmark accepts the study; the cross defers it. Flags indicate section presence, not clinical correctness.

![Proposed CT abdomen row](docs/screenshots/05-approve.png)

### 6. Reconcile the batch

Open the clock in Audit. Select a count to filter outcomes. Retry failed files with the circular arrows or revisit deferred ones with the eye. Only accepted entries contribute to totals. Duplicate detection catches identical files, not every revision of the same study.

![Eight inputs with five accepted and three other outcomes](docs/screenshots/06-history.png)

### 7. Export the month

Select a month. Search narrows the visible table only. CSV and PDF exports include the entire month.

![Accepted studies across four modalities](docs/screenshots/07-month.png)

### 8. Inspect the one-page summary

Review volumes and documentation checks against the source records before relying on the totals.

<img src="docs/screenshots/08-summary.png" width="520" alt="Example monthly summary with four studies">

## Configuration and privacy

The app copies defaults into `%LOCALAPPDATA%\SonoDesk` on first use. Edit that copy of `config.ini` and restart. Set `SONO_HOME` to a dedicated local test folder to isolate runs. Port 11538 is the default. The watcher is off by default. Enable only in a controlled dummy workstation test. A window title does not verify patient identity.

The login locks the interface, **not files on disk**. SQLite, import paths, PDFs, optional source images and CSVs may contain sensitive data. They persist on uninstall. Use a dedicated OS account, encrypted storage, no clipboard synchronization and no synced folders. Verify offline behavior independently. Never attach real reports, credentials or identifying screenshots to issues.

## Testing

From an activated virtual environment:
~~~powershell
python -m pip install pytest
mkdir build -Force
$env:PYTHONPATH = "."
python -m pytest -q
python tests/imports4.py
python tests/motion.py
python tests/security_ui.py
python tests/themes.py
python tests/flow.py
~~~

The last test requires the running model. UI tests use isolated temporary data and automated confirmations. They do not test Windows clipboard behavior. The NSIS recipe is for maintainers: it requires a separately staged Windows Python environment, runtime and approved model files under `build/win`, the optional voice assets, `build/worksheet.png`, and the manifest generated by `scripts/removal.py`. No ready-to-run installer or weights are published.

## Licensing

Original application code: [MIT](LICENSE). [Inter](Inter-LICENSE) is included under the SIL Open Font License. Third-party packages, runtimes and models retain their own terms: [Ollama](Ollama-LICENSE), [LiquidAI](LFM-LICENSE), [TinyASR](TinyASR-LICENSE), [Silero](Silero-LICENSE), and [Qt for Python](https://doc.qt.io/qtforpython-6/licenses.html). Check their requirements before distributing a binary.
