# In Sublime Text

The same checks work in Sublime Text 4. The mistakes are underlined while you type, and where one repair makes sense there is a link for it.

```{image} ../marks.png
:alt: A zone file in Sublime Text. Five lines are underlined, and beside each stands what is wrong, with a link that repairs it where one can.
```

## Install

1. In Sublime Text, open *Preferences* and then *Browse Packages…*. A folder opens.
2. Clone the repository into that folder under the name `DNS Zone Check`:

   ```
   git clone https://github.com/arabyhost/dns-zone-check "DNS Zone Check"
   ```

The name matters, because the menu and the settings are looked for under it. `git pull` in that folder brings a new version.

## Use

Open a zone file, or paste one into a new tab. Open the command palette with <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd>, on a Mac with
<kbd>Cmd</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd>, and choose one of these:

| Command | |
| --- | --- |
| *DNS Zone Check: Check This File* | Marks the mistakes and lists them at the bottom. From then on the marks follow what you type |
| *DNS Zone Check: Clear* | Takes the marks away |

<kbd>F4</kbd> goes from one mistake to the next.

## Settings

*Preferences: DNS Zone Check Settings* in the command palette opens them:

```{literalinclude} ../../DNS Zone Check.sublime-settings
:language: none
```

With `check_on_save`, files with one of these endings are checked each time you save them.

There is no key for the command, so that it takes none of yours. To add one, open *Preferences* and *Key Bindings*:

```json
{ "keys": ["ctrl+alt+z"], "command": "dns_zone_check" }
```
