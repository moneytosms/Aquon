# Publish Aquon

1. Push this directory to the public `moneytosms/aquon` repository. Include hidden files such as `.github/` and `docs/.nojekyll`.
2. In **Settings → Pages → Build and deployment**, select **Deploy from a branch**, then **main**, then **/docs**. Save. Do not change the personal Pages repository. GitHub project Pages deploy at the repo’s own path.
3. Confirm the Pages URL it reports, then open its `demo/` path in a signed-out browser. Play the video and check the accompanying evidence. Use the verified link in the Hack2skill video field; use the GitHub repo URL in the separate source field.
4. Open Actions → Aquon verification. Both the local and Docker jobs have to pass for a green run. Download the per-trial Docker artifact, then update the deck/site claims or use them as-is with the pending caveat until the result is actually verified. A public Pages deploy is not a replacement for Docker evidence.
5. Use the field copy in `PORTAL.md` and `docs/assets/Aquon-Pitch.pdf`. The portal's current form and receipt control submission. Do not mark Aquon submitted until Hack2skill shows it accepted the entry.

If the repository is empty and you need to publish from your own signed-in terminal, run these from the extracted release folder:

```bash
git init -b main
git add -A
git commit -m "Publish Aquon Coding Task Factory"
git remote add origin https://github.com/moneytosms/aquon.git
git push -u origin main
```

If the remote already has a commit, clone it and copy the release contents into that checkout instead. Do not force push. If the token cannot write workflow files, push using a properly authorized GitHub session.
