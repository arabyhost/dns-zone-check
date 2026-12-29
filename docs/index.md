---
myst:
  html_meta:
    description: dns-zone-check reads a DNS zone file and names the line that will not work, before it is live. Command, Python module and Sublime Text package.
---

# dns-zone-check

A zone file is a text with the DNS records of a domain. A mistake in it is easy to make and hard to see: a dot is missing at the end of a name, and mail
goes to `mail.example.com.example.com`. Nobody notices until customers say that their messages come back.

This command reads the file and tells you before it is live:

```text
example.zone:9:22: error: The dot at the end is missing, so DNS reads mail.example.com.example.com.
```

It knows about names, addresses, CNAME, MX, NS, SRV, CAA and SOA records, and it reads the text records behind your mail: SPF, DKIM and DMARC.
It asks no server, not even DNS, so nothing leaves your computer. It is written in Python, without dependencies.

The same checks work in three places: as a command, inside Sublime Text, and from your own Python code.

## Where to begin

- New here: the [tutorial](tutorial.md) repairs a broken zone, mistake by mistake.
- You have a zone to check: [install](install.md) it, and see [where to get your zone as a file](howto/export.md).
- You keep zones in a repository: [check them before each deployment](howto/before-deploy.md).
- You write zones in an editor: [Sublime Text](howto/sublime.md) marks the mistakes while you type.
- You want to know what a message means: [names and records](reference/records.md), and [SPF, DKIM and DMARC](reference/mail.md).

To check one zone without installing anything, there is [a page that does it in the browser](https://arabyhost.com/en/tools/zone-file-checker/).

Made by [ArabyHost](https://arabyhost.com/en/), a web host in Cairo. MIT licence.

## بالعربية

أداة تقرأ ملف منطقة DNS قبل نشره وتجد أخطاءه: نقطة ناقصة في آخر الاسم، أو سجل DMARC قطعته فاصلة منقوطة، أو سجل SPF ثانٍ يعطّل الأول. تعمل من سطر الأوامر وفي Python وداخل Sublime Text، ولا ترسل شيئًا خارج جهازك. من [عربي هوست](https://arabyhost.com/domain-registration/)، لحجز الدومينات والاستضافة.

```{toctree}
:hidden:

tutorial
install
```

```{toctree}
:hidden:
:caption: Guides

howto/export
howto/before-deploy
howto/python
howto/sublime
```

```{toctree}
:hidden:
:caption: Reference

reference/command
reference/records
reference/mail
limits
changelog
```
