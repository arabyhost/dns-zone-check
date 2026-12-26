# Get your zone as a file

## From cPanel

The zones are files on the server, one for each domain:

% skip: needs a cPanel server
```shell
dns-zone-check /var/named/example.com.db
```

## From Cloudflare

In the dashboard, open the domain, then *DNS* and *Records*. *Import and Export* has a link that downloads the zone as a text file. The comments in it are
ignored.

## From BIND, NSD, Knot and PowerDNS

BIND, NSD and Knot read their zones from files, and the path stands in their configuration. PowerDNS with a database prints a zone with:

% skip: needs PowerDNS
```shell
pdnsutil list-zone example.com | dns-zone-check -
```

## From a name server that allows it

A name server can send a whole zone to somebody who has permission. This is called a transfer, or AXFR. `-` reads from the pipe:

% run: bash $TRY/named.sh
```console
$ dig @127.0.0.1 -p 5300 example.com AXFR | dns-zone-check -
-:11:1: error: There may be only one SPF record for a name. With two, receivers use neither.
```

Most name servers refuse this to strangers. You then see nothing, because `dig` prints only a comment, and an empty answer has no mistakes in it. Look at
the output of `dig` alone when you are not sure:

```console
$ dig @127.0.0.1 -p 5300 example.org AXFR
...
; Transfer failed.
```

## Without a file

If you can only see your records on a page, copy the ones you want to check into a text file. A few lines without the rest of the zone are fine. The checker then leaves out the questions that
only a whole zone can answer, such as whether a name exists.

Say which zone they belong to with a first line, and it can also see a missing dot:

% fresh
```{code-block} none
:caption: part.zone

$ORIGIN example.com.
shop  IN CNAME shop.example.com
@     IN TXT   "v=spf1 mx"
```

```console
$ dns-zone-check part.zone
part.zone:2:16: error: The dot at the end is missing, so DNS reads shop.example.com.example.com.
part.zone:3:16: warning: The record does not say what to do with other servers. End with ~all or -all.
```
