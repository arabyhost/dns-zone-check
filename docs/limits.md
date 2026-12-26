# What it cannot know

The checker reads a text, and asks nobody. That makes it quick and private, and it sets the limits:

- **Whether a server answers.** An address can be right in its form and lead to a machine that is switched off.
- **What other domains hold.** An `include` in an SPF record can lead to ten more questions. It is counted as one, unless the other record is in the same
  file. So the real number can be higher than the one in the message, and never lower.
- **Whether the live DNS is the same as your file.** Compare the two with `dig` after you publish.
- **What you meant.** `mail` with the address of your web server is a valid record.
- **DNSSEC.** The records are read, and signatures are not verified.

## If you think that it is wrong

A missing dot before an ending such as `.net` is a guess, and it is reported as a *warning* for that reason. If you really have a name `sites.example.net` inside
your zone, ignore it.

*… is not in this zone* appears only when the file has an SOA record, which means that it is complete. It does not see names that come from `$INCLUDE`, from
`$GENERATE` or from a second file. Names below another name server (a delegation) and names that a wildcard covers are not reported.

Everything else that is reported without a reason is a mistake in the checker. Please [open an issue](https://github.com/arabyhost/dns-zone-check/issues) with the
line that caused it. You can replace your domain with `example.com`.
