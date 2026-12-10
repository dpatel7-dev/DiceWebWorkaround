# DiceWebWorkaround

A second copy of the whole website: the front page, the DiceOS page, DiceWeb, every app's page, the
installers and DiceLink's mailbox. It's the same as djp7.pythonanywhere.com, on a second
PythonAnywhere account, for two things:

- **When the main website isn't loading.** Open this one instead and carry on.
- **Trying something out.** Put a new DiceWeb (or a new version of the website) here first, use it for
  a while, and only then put it on the main website.

```
/            the front page, as on the main website
/dice        the DiceOS page
/diceweb/    DiceWeb
/hyperion    Hyperion, the AI chip, and /hyperion/lab, its Lab
/helios      Helios, and /helios/key, which makes Helios keys for this copy
/backup      which copy this is, as JSON
```

Things the website keeps for you (Dice Cloud, DiceLink, chats in gossip and pigeon, Helios accounts and keys) are
kept on this account, apart from the main website's.

It's Python's own library and nothing else.

## Putting it on a new PythonAnywhere account

You do this once. Every step is in a web page, no Terminal on your own computer needed.

1. **Make the account.** Go to pythonanywhere.com, sign up for a free "Beginner" account, and confirm
   your email. Your website will be at `YOURNAME.pythonanywhere.com`.
2. **Get the files.** Open the **Consoles** tab, click **Bash**, and type:

   ```
   git clone https://github.com/dpatel7-dev/DiceWebWorkaround
   ```

   (It's a private repository? Then type your GitHub name, and a token from
   github.com → Settings → Developer settings → Personal access tokens as the password.)
3. **Make the website.** Open the **Web** tab → **Add a new web app** → Next → **Manual configuration**
   (not Flask, not Django) → pick the newest **Python 3** → Next.
4. **Point it at DiceWebWorkaround.** Still on the Web tab, click the link next to
   **WSGI configuration file**. Delete everything in that file, paste in everything from
   `pythonanywhere_wsgi.py` (in this repository), change `YOURNAME` to your PythonAnywhere username,
   and click **Save**.
5. **Turn on HTTPS.** On the Web tab, find **Force HTTPS** and turn it on.
6. **Start it.** Click the big green **Reload** button at the top of the Web tab.
7. **Check it.** Open `https://YOURNAME.pythonanywhere.com`. You get the front page, the same as the
   main website. `https://YOURNAME.pythonanywhere.com/backup` says which copy it is.

Free PythonAnywhere websites go to sleep if nobody touches them for three months: the Web tab has a
**Run until 3 months from today** button that keeps it going.

### The Hyperion Lab here too (optional)

The Lab works on this copy as well, so you can test Hyperion even when the main website is down. Set
up the main website's Lab first (project-site's README, "The Hyperion Lab"), then here, in a Bash
console on this account:

```
cd ~/DiceWebWorkaround/site && python3 site_hyperion.py setup
```

Paste the same GitHub token (or make a second one the same way). When it asks for the Lab secret,
**paste the main website's Lab secret** (on the main account: `cd ~/project-site && python3
site_hyperion.py show`), because GitHub keeps only one `HYPERION_LAB_SECRET`. Then **Reload** on the
Web tab. The settings stay in `~/site-data` on this account, not in this repository.

### Hyperion's models, live here too (optional)

`/hyperion/try` lets visitors try Hermes, Orion and Kepler. It needs numpy, the models' code and their
trained files on this account too. In a Bash console on this account:

```
pip3 install --user numpy
cd ~/DiceWebWorkaround/site && python3 site_models.py setup
```

It fetches the code from GitHub and asks for a Hugging Face **Read** token for the trained files
(it uses it once and doesn't keep it). If a file can't be downloaded here, it says which, and how to
upload it on the **Files** page instead. Then **Reload** on the Web tab. `python3 site_models.py show`
says what's there. Until it's set up, the page still opens and says the models aren't here yet.


### Helios here too, with its own keys (optional)

The backup can make Helios keys and run the Helios app (`/helios/app`), so Helios keeps working when the main
website doesn't load. It uses the same Nyx models on RunPod, but it has **its own accounts and keys**: a key made
here works with this website only. So its key page shows the whole line to type on a computer, with this website's
address in it, like `helios login https://NAME.pythonanywhere.com`. (Helios 1.3.0 or newer: `pca update`.)

In a Bash console on this account:

1. Get the newest copy:
   ```
   cd ~/DiceWebWorkaround && git pull
   ```
2. Set up Helios:
   ```
   cd ~/DiceWebWorkaround/site && python3 site_helios.py setup
   ```
   - **RunPod API key**: the same one as the main website is fine (or make another at runpod.io, Settings, API
     Keys). Nothing shows while you paste.
   - **Phaethon-Nyx endpoint ID**: `uctnhvvkpryplq`, then `vllm`
   - **Phaethon-Code-Nyx endpoint ID**: `dicdoh01bm169v`, then `vllm`
   - **hyperion endpoint ID**: `j888de7rj6i7e7`
   - **The limits**: Enter keeps them, but both websites spend from the same RunPod account, so a smaller
     **dollars a month** here (say `10`) keeps the two together low.
3. Set up **Sign in with GitHub** for this website (no email or phone needed):
   ```
   python3 site_helios.py github
   ```
   Press Enter to keep the address it suggests (this account's own). It shows two addresses: make a **new**
   GitHub OAuth app with them at github.com/settings/applications/new (the backup needs its own app, because
   GitHub sends people back to one website only), then paste its Client ID and a client secret.
4. `python3 site_helios.py check` says whether this website can reach the endpoints and GitHub.
5. **Reload** on the Web tab.

Then open `https://NAME.pythonanywhere.com/helios/key`, press **Sign in with GitHub**, and press **Make a key**.
Copy the key, and on your computer type the line the page shows, then paste the key. In the Helios app on your
computer: **Use a Helios key**, then **Made on the backup website?**, and put this website's address in. Until
step 2 is done, `/helios/app` opens and says the models aren't set up here yet.

## Updating it

On your own computer, with project-site cloned next to this repository:

```
python3 tools/sync.py          # copies the website into site/
python3 tools/sync.py --check  # or just: is site/ out of date?
git add -A && git commit -m "The website, up to date" && git push
```

Trying out a DiceWeb that isn't on the main website yet:
`python3 tools/sync.py --diceweb ../DiceWeb` (it takes the place of the website's own DiceWeb, here only).

Then on PythonAnywhere: **Consoles** → Bash →

```
cd DiceWebWorkaround && git pull
```

and **Reload** on the Web tab.

## Tests

```
python3 -m unittest discover -s tests
```
