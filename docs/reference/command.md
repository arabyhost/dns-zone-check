# The command and the module

## `dns-zone-check`

% skip: a pattern
```text
dns-zone-check [--format text|sarif] FILE [FILE ...]
```

`-` as a file reads from the pipe. The files have to be in UTF-8, which includes plain ASCII. Wildcards such as `zones/*.zone` are the work of your shell.

Each mistake is one line, in the form that compilers use, so many editors can jump to the place:

% skip: a pattern
```text
FILE:LINE:COLUMN: LEVEL: MESSAGE
```

| Level | Meaning |
| --- | --- |
| `error` | It will not work, or not as it is written |
| `warning` | It probably is not what you meant, or it will be a problem one day |
| `note` | It may be right, and you should know |

| The command ends with | When |
| --- | --- |
| `0` | No errors. There can be warnings and notes |
| `1` | At least one error, or the command was started without a file |
| `2` | A file could not be read. The files after it are not checked |

% fresh
```console
$ dns-zone-check missing.zone; echo "ended with $?"
missing.zone: [Errno 2] No such file or directory: 'missing.zone'
ended with 2
```

`--format sarif` writes one report in [SARIF](https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html) for all files, with the line and column of each finding, for GitHub
code scanning and other programs that read it. `--version` says the version, and `--help` shows examples. There is no configuration file.
`python -m dnszone` is the same command.

## What it reads

- Zone files as in RFC 1035, with `$ORIGIN`, `$TTL`, brackets, comments, and lines that take the name from above.
- `$INCLUDE` and `$GENERATE` are left out: the files are not opened, and the records are not made. So a name that comes from there can be reported as
  *not in this zone*.
- Exports of cPanel and Cloudflare, and the answer of `dig AXFR`.

## The module

`dnszone.check(text, origin="")`
: Returns a list of `Problem`, in the order of the text.

`dnszone.parse(text, origin="")`
: Returns a `Zone` with `records`, `problems` and `origin`. Here `problems` has only the mistakes in the form of the file.

`origin` is the name of the zone, for a text that does not say it. A `$ORIGIN` line or the SOA record of the text is used if there is one.

These are named tuples:

```{fields}
Problem: `start` and `end` are positions in the text. `level` is `error`, `warning` or `note`. `fix` is a `Fix`, or `None`.
Fix: `new` belongs in place of the text from `start` to `end`, where `old` stands now. `label` is a text for a button.
Record: `name` is the full name, and `data` a list of `Token`. `ttl` is in seconds, or `None`. `owner` and `kind` are the tokens of the name and the type. `comment` is the comment at the end of the line. `origin` is what the names in the data belong to, and `owner_origin` the same for the name itself.
Token: `text` is without quotation marks, and `quoted` says whether there were any.
Zone: `records` and `problems` are lists, and `origin` is the name of the zone.
```
