# Steam price watch
1. Create a GitHub repo, upload these files (keep the .github folder).
2. Discord: channel settings > Integrations > Webhooks > New Webhook > Copy URL.
3. Repo > Settings > Secrets and variables > Actions > New secret: DISCORD_WEBHOOK = that URL.
4. Repo > Settings > Pages > Deploy from branch > main / root.
5. Actions tab > "Track Steam prices" > Run workflow. Edit watchlist.json to change items/targets.
