# TXT, SPF, DKIM and DMARC

The records that decide whether your mail arrives are all text, so no DNS server complains about them. The answers under the lines are made by the
checker when this page is built, as on [the page about names and records](records.md).

## Quotation marks

A semicolon begins a comment in a zone file. Without quotation marks a DMARC record ends at the first one:

```{finds}
_dmarc IN TXT v=DMARC1; p=quarantine
```

Without quotation marks, the spaces are lost as well:

```{finds}
@ IN TXT v=spf1 mx -all
```

One quoted text holds 255 bytes. A longer one is written as several, one after the other, and DNS joins them:

```{finds}
note IN TXT "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
```

## SPF

A domain has one SPF record. Whoever adds a newsletter service often adds a second:

```{finds}
@ IN TXT "v=spf1 mx ~all"
@ IN TXT "v=spf1 include:news.example.net ~all"
```

Put both into one: `"v=spf1 mx include:news.example.net ~all"`.

```{finds}
@ IN TXT "v=spf1 mx"
```

```{finds}
@ IN TXT "v=spf1 mx +all"
```

```{finds}
@ IN TXT "v=spf1 mx ?all"
```

```{finds}
@ IN TXT "v=spf1 mx ~all include:news.example.net"
```

A word that SPF does not know makes the whole record worthless:

```{finds}
@ IN TXT "v=spf1 mx ipv4:203.0.113.10 ~all"
```

```{finds}
@ IN TXT "v=spf1 ip4:203.0.113.300 ip4:2001:db8::1 include: ~all"
```

```{finds}
@ IN TXT "v=spf1 mx redirect="
```

```{finds}
@ IN TXT "v=spf1 ptr ~all"
```

```{finds}
@ IN TXT "v=spf1,mx,~all"
```

DNS joins the pieces of a long text without a space between them:

```{finds}
@ IN TXT "v=spf1 include:one.example.net" "include:two.example.net ~all"
```

A receiver asks at most ten questions for one record. The checker counts one for each `include`, `a`, `mx`, `ptr`, `exists` and `redirect`, and follows
an `include` when the other record is in the same file:

```{finds}
@    IN TXT "v=spf1 a mx include:one include:_spf.example.com ~all"
_spf IN TXT "v=spf1 a:a.example.net a:b.example.net a:c.example.net a:d.example.net a:e.example.net a:f.example.net a:g.example.net ~all"
```

```{finds}
@ IN SPF "v=spf1 mx ~all"
```

## DKIM

A DKIM record holds a public key. A part that is lost while it is copied is the usual reason why signatures fail:

```{finds}
s1._domainkey IN TXT "v=DKIM1; k=rsa; p=MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCofV5sTbY4FcAx2mFXnBNs5p9mAJ3Cr"
```

```{finds}
s1._domainkey IN TXT "v=DKIM1; k=rsa; p=MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCofV5sTbY4FcAx2mFXnBNs5p9mAJ3C"
```

```{finds}
s1._domainkey IN TXT "v=DKIM1; k=rsa; p=MFwwDQYJKoZIhvcNAQEBBQADSwAwSAJBAMdwV1LprL5q7cN+y80IylMJQHXP1Vj1jaTpYCa+bvz4LfTkC8lUauzQOLOyb8+HoGDNh6P96kvJu7WYYk06SC8CAwEAAQ=="
```

```{finds}
s1._domainkey IN TXT "v=DKIM1; p=MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCofV5sTbY4FcAx2mFXnBNs5p9mAJ3Cr/0JHdeQ9HM+YRZaUt8AqnPY4wV6nmCeFYEV7cX5DXFGVe7es2D+jCwhFrKpSArDt0uLuT1lv5VpszgiC74ftDkxzfXZNwkyecwKpUj2Rdot8fLVU0r74eYqT3uF7YhrxlWY+clZiy+Q9wIDAQAB"
```

```{finds}
s1._domainkey IN TXT "v=DKIM1; k=ed25519; p=MTIzNA=="
```

```{finds}
s1._domainkey IN TXT "v=DKIM1; k=ecdsa; p=MTIzNA=="
```

```{finds}
s1._domainkey IN TXT "v=DKIM2; k=rsa"
```

An empty key is how you say that a key is no longer in use:

```{finds}
s1._domainkey IN TXT "v=DKIM1; p="
```

## DMARC

The record belongs to the name `_dmarc`:

```{finds}
@ IN TXT "v=DMARC1; p=none"
```

```{finds}
_dmarc IN TXT "v=dmarc1; p=none"
```

```{finds}
_dmarc IN TXT "v=DMARC1; p=quarantaine"
```

```{finds}
_dmarc IN TXT "v=DMARC1; rua=mailto:dmarc@example.com"
```

```{finds}
_dmarc IN TXT "v=DMARC1; p=none; rua=dmarc@example.com"
```

```{finds}
_dmarc IN TXT "v=DMARC1; p=none; p=reject; quarantine; fo=2; policy=none"
```

Reports may go to an address on another domain, if that domain agrees:

```{finds}
_dmarc IN TXT "v=DMARC1; p=none; rua=mailto:a1b2@reports.example.net"
```

[RFC 9989](https://www.rfc-editor.org/rfc/rfc9989.html) replaced the first DMARC standard in 2026 and removed three tags:

```{finds}
_dmarc IN TXT "v=DMARC1; p=quarantine; pct=100"
```

```{finds}
_dmarc IN TXT "v=DMARC1; p=quarantine; pct=20; ri=86400; rf=afrf"
```
