# DiceWebWorkaround

A second home for DiceWeb. It's the same DiceWeb as the one on the main website
(djp7.pythonanywhere.com/diceweb), on a website of its own, for two things:

- **When the main website isn't loading.** Open this one instead and carry on.
- **Trying something out.** Put a new DiceWeb here first, use it for a while, and only then put it on
  the main website.

DiceWeb runs in your browser, so everything on the screen works here: the desktop, DiceTV, the apps,
the games, SereneTab, Terminal. The few things that need a website behind them (Dice Cloud, DiceLink,
Dice Drop, gossip) still use the main website, because that's where your things are kept.

```
/            DiceWeb
/healthz     "ok" when it's up
/version     which DiceWeb this is
```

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
7. **Check it.** Open `https://YOURNAME.pythonanywhere.com`. DiceWeb starts. (And
   `https://YOURNAME.pythonanywhere.com/healthz` says `ok`.)

Free PythonAnywhere websites go to sleep if nobody touches them for three months: the Web tab has a
**Run until 3 months from today** button that keeps it going.

## Updating it

On your own computer, with DiceWeb cloned next to this repository:

```
python3 tools/sync.py          # copies DiceWeb into diceweb/
python3 tools/sync.py --check  # or just: is diceweb/ out of date?
git add -A && git commit -m "DiceWeb x.y.z" && git push
```

Trying out a DiceWeb that isn't on GitHub yet: `python3 tools/sync.py --from /path/to/that/DiceWeb`.

Then on PythonAnywhere: **Consoles** → Bash →

```
cd DiceWebWorkaround && git pull
```

and **Reload** on the Web tab.

## Tests

```
python3 -m unittest discover -s tests
```
