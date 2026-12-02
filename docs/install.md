# Install the skill

Pick the tool you use. The skill is the folder `skills/print-management-analyzer/`, with a
`SKILL.md` file, a `references/` folder and a `scripts/` folder with a small
Python check script. The skill works without the script; the script only
helps where the assistant can run Python.

<!-- REVIEW: Nurlin to walk through each method once and update the screen names if they've moved. -->

- [Claude on the web or desktop app](#claude-on-the-web-or-desktop-app)
- [Claude Code](#claude-code)
- [Microsoft Copilot Studio](#microsoft-copilot-studio)
- [Other AI assistants](#other-ai-assistants)

---

## Claude on the web or desktop app

Skills work in claude.ai and the Claude desktop app on plans where Skills are
available. Code execution and file creation must be turned on under
**Settings > Capabilities**. On Team and Enterprise plans, an owner controls this.

1. Download `print-management-analyzer.zip` from the repository's **Releases** page. Or
   build it yourself (see [Build the zip file](#build-the-zip-file)).
2. In Claude, open **Customize > Skills**.
3. Select **+**, then **+ Create skill**, then **Upload a skill**, and upload the
   zip.
4. Turn the skill on from its row in the list.
5. Start a new chat, attach a Print management export (or one of the files in
   `samples/`) and ask, for example: *"Customer US-001's sales invoice in USMF
   came out on the old layout. Why?"* Claude picks the skill by itself.

Team and Enterprise admins can also add the skill for everyone in the
organization.

### Build the zip file

The zip must contain the skill folder at the top level
(`print-management-analyzer/SKILL.md`).

With Python 3 installed, from the repository folder:

```bash
python3 scripts/build_zips.py
```

The zip is written to `dist/`.

Without Python, on Windows PowerShell:

```powershell
Get-ChildItem skills -Directory | ForEach-Object {
  Compress-Archive -Path $_.FullName -DestinationPath "dist\$($_.Name).zip" -Force
}
```

(Create the `dist` folder first.)

---

## Claude Code

### As a plugin (recommended)

In Claude Code, run:

```text
/plugin marketplace add DynAax-AB/dynaax-d365fo-print-management
/plugin install d365fo-print-management@d365fo-print-management
```

Restart Claude Code if the skill doesn't show straight away.

Then open a folder that holds your Print management export in Claude Code
and ask, for example: *"Why did customer US-001's invoice print on the old
layout? The setup is in print-setup.csv."* Claude reads the file and can run
the check script; it doesn't change any files unless you ask it to, and it
never connects to F&O.

### By copying the folder

Copy the `skills/print-management-analyzer` folder to one of these places:

- `~/.claude/skills/` to use it in every project, or
- `.claude/skills/` inside a shared project folder, so the whole team gets it.

On Windows, `~` is your user folder, for example `C:\Users\you\.claude\skills\`.

---

## Microsoft Copilot Studio

Copilot Studio can [upload skill files](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/skills-add-existing) directly on agents built with
the Microsoft Copilot harness. Using these agents can consume Copilot Credits.
This works well for a support agent in Teams that key users ask about
documents that printed wrongly.

The zip on the Releases page is built for Claude, with the skill inside a folder.
For Copilot Studio, make a zip with `SKILL.md` at the top level. From the
repository folder on macOS or Linux:

```bash
mkdir -p dist && cd skills/print-management-analyzer && zip -r ../../dist/print-management-analyzer-copilot.zip . -x test-questions.md
```

On Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force dist | Out-Null
$files = Get-ChildItem skills\print-management-analyzer -Exclude test-questions.md
Compress-Archive -Path $files.FullName -DestinationPath dist\print-management-analyzer-copilot.zip -Force
```

Then add the skill to your agent:

1. Open your agent in Copilot Studio and select the **Build** tab.
2. In the components panel, select **Skills**.
3. In **Add skill**, select **Upload a skill**, then upload the zip.
4. Test in the **Preview** tab with the questions in `test-questions.md` and the
   exports in `samples/`.

### If your agent doesn't show Skills

Older agents can use the same files as knowledge:

1. In Copilot Studio, open the agent.
2. Under **Knowledge**, choose **Add knowledge > Files** and upload:
   - `SKILL.md` (rename it `print-management-analyzer.md`), and
   - every file in the `references/` folder.
   The `scripts/` folder isn't needed here; the agent follows the same steps
   by hand.
   If your tenant doesn't accept `.md` files, rename them to `.txt`.
3. Paste the text below into the agent's **Instructions**.
4. Test with the questions in `test-questions.md` and the exports in `samples/`.

Instructions to paste:

```text
You explain why a Dynamics 365 Finance or Supply Chain Management document
printed or was emailed with the wrong report format, destination, number of
copies or footer, from the Print management setup the user gives you.

Follow the print-management-analyzer guide in your knowledge files. Resolve
the effective setting for the original and each copy, level by level
(transaction, then account, then module), and show the path. Conditional
settings are tried in order and the first match wins. Then list what looks
wrong in the setup, what was not supplied, and read-only checks in F&O.

Work on one environment at a time and never compare environments. Mask the
local part of every email address. Never say you changed the setup.
```

---

## Other AI assistants

Any assistant that accepts custom instructions or uploaded documents can use the
skill as knowledge: upload the `SKILL.md` and `references/` files as documents,
and paste the instructions above.

---

## Updating

When a new version is released, upload the new zip (Claude), pull the plugin
update (Claude Code: `/plugin marketplace update`), or use **Replace** on the
uploaded skill (Copilot Studio).
