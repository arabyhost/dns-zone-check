# Install

You need Python 3.8 or newer.

% fresh
```shell
pip install dns-zone-check
```

% run: python -m pip install -q $SOURCE
Check that it works:

```console
$ dns-zone-check --help
Checks DNS zone files.

  dns-zone-check example.com.zone          name one file or several
  dig @ns1.example.com example.com AXFR | dns-zone-check -

Each line of the answer is file:line:column: level: what is wrong. It leaves with 1 when there is an error.
```

## Other ways

On Linux with Snap:

% skip: tried in a step of its own
```shell
sudo snap install dns-zone-check
```

The snap can read files in your home directory only. Send it other files through the pipe: `sudo cat /etc/bind/db.example.com | dns-zone-check -`.

On Slackware there is a script on [SlackBuilds](https://slackbuilds.org/repository/15.0/network/dns-zone-check/).

On a server where you may not install anything, download the [source](https://github.com/arabyhost/dns-zone-check) and run it from its folder:

% skip: the folder is not here
```shell
python -m dnszone /path/to/example.com.zone
```

For the editor, see [Sublime Text](howto/sublime.md).
