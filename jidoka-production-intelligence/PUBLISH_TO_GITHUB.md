# Publish this folder as a GitHub repository

1. On GitHub, create an empty repository named `jidoka-production-intelligence` (do not add a README, license or `.gitignore`, because these are already present here).
2. Open a terminal in this extracted folder and run:

```bash
git init
git add .
git commit -m "Add local Jidoka production intelligence adaptation"
git branch -M main
git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/jidoka-production-intelligence.git
git push -u origin main
```

3. Before submitting the repository in an application, run the local setup in `local_lab/` and make sure you can explain the data-generation assumptions, model split, evaluation metrics and what-if dashboard.

The nested `.gitignore` intentionally excludes generated training CSVs and model artifacts. They are recreated by the documented commands.
