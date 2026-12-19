# Stellar Period Recovery | Compatibility Starter Pack

This pack configures compatibility checks for your existing Python research repository. It is not a replacement project and it does not change your experiment.

## 1. Install the template

1. Extract this ZIP in a separate directory.
2. Copy the **contents** of the `copy-into-repo/` folder into the directory that contains your existing `README.md` and `stellar_period_recovery.ipynb`. Preserve the `.github/workflows/` directory. No file in this pack replaces your README or Python source.
3. Open `gitignore-additions.txt` and merge any missing entries into your existing `.gitignore`. Do not replace the existing file. Keep `figures/`, `results/`, and `output/pdf/stellar_period_recovery.pdf` if you intend to share their contents.
4. Add the following optional link to your existing README: `[Technical compatibility and reproduction](COMPATIBILITY.md)`.

## 2. Create the GitHub repository

Use `stellar-period-recovery`, **Private**, and **No license** if that is still your preference. Do not initialize a second README or .gitignore on GitHub. Use **SHA-1** for the simplest tooling compatibility, or **SHA-256** if your Git tools support it. Match your local and remote object formats. Do not try to change the format later in place. This choice does not affect the notebook or control copying. [GitHub repository compatibility](https://docs.github.com/en/repositories/creating-and-managing-repositories/about-repositories#about-sha-256-repositories)

If starting locally from an uninitialized folder, run just one of these in your project directory:

```powershell
# Recommended default:
git init -b main

# Alternative, only when the empty GitHub repository is also SHA-256:
git init -b main --object-format=sha256
```

Then run `git rev-parse --show-object-format` before adding the remote. Review `git status --short --ignored` and use `git add -n .` to preview staged paths. Do not commit virtual environments, local credentials, scratch tools or private documents. No push is required to install this template.

## 3. Prove compatibility

1. Follow `COMPATIBILITY.md` from a clean local environment.
2. After you push to your intended private repo, open **Actions → Technical compatibility**. This workflow also has **Run workflow** once it is available on the default branch.
3. Check each platform separately. Record the run URL, commit, OS and Python version in the compatibility document. A queued or skipped job is not evidence of compatibility.
4. Verify Colab manually on a fresh CPU runtime. Its result is separate from the CI matrix.

No workflow has run on GitHub yet. The template neither creates a repository nor changes its visibility.