# Hedoniq – Onboarding collaborateur (1-click)

## Étapes ultra-simples
1. **Cloner** ce dépôt (accès privé).
2. **Double-cliquer** `scripts/Setup.command` (Mac) ou `scripts/Setup.bat` (Windows).
   - Le script configure les hooks Git (bloque le push direct sur `main`)
   - Crée l'environnement `venv` et installe les dépendances
3. **Démarrer l'API** : `./start.sh`
4. **Flow Git**
   - Créer une branche: `git switch -c feat/ma-tache`
   - Commit/push: `git add -A && git commit -m "feat: ..." && git push -u origin HEAD`
   - Ouvrir une PR: `gh pr create --base main --fill` puis merger: `gh pr merge --squash --delete-branch`
   - Revenir à jour: `git switch main && git fetch origin && git reset --hard origin/main`
