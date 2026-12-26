# Names and records

Every mistake that the checker knows, with a line that has it. Under each line stands what the checker answers. These answers were not typed
in: they are made by the checker when this page is built.

The examples belong to the zone `example.com`, which already has its SOA record and two name servers. *error* means that something will not work,
*warning* that it probably is not what you meant, and *note* that it may be right and you should know.

## Names

In a zone file, a name without a dot at the end is short for a name inside the zone. This is the most frequent mistake of all:

```{finds}
shop IN CNAME shop.example.com
```

If the name ends like a domain on the internet, the checker can only guess, so it warns:

```{finds}
blog IN CNAME sites.example.net
```

A record holds a name, and never the address of a page:

```{finds}
blog IN CNAME https://sites.example.net/shop
```

Names in other alphabets have a form in ASCII, which starts with `xn--`:

```{finds}
متجر IN A 203.0.113.10
```

```{finds}
متجر..shop IN A 203.0.113.10
```

```{finds}
this-name-goes-on-and-on-until-it-has-more-than-the-sixty-three-letters IN A 203.0.113.10
```

When the file has an SOA record, it is a whole zone, so a name inside it has to be there:

```{finds}
www IN CNAME shop
```

## CNAME

A CNAME says "everything about this name is over there". So nothing can stand beside it:

```{finds}
www IN CNAME shops.example.net.
www IN TXT "v=spf1 -all"
```

```{finds}
www IN CNAME shops.example.net.
www IN CNAME pages.example.net.
```

For the same reason the name of the zone itself cannot have one:

```{finds}
@ IN CNAME shops.example.net.
```

```{finds}
www IN CNAME www
```

```{finds}
www IN CNAME 203.0.113.10
```

## A and AAAA

```{finds}
www IN A 203.0.113.300
```

```{finds}
www IN A shops.example.net.
```

```{finds}
www IN A 203.0.113.10 203.0.113.11
```

```{finds}
www IN A 2001:db8::10
```

Addresses like this one are right in a zone that only your office uses, so it is a note:

```{finds}
printer IN A 192.168.1.20
```

## MX

```{finds}
@ IN MX mail.example.net.
```

```{finds}
@ IN MX 10
```

A mail server needs a name with an address of its own:

```{finds}
@    IN MX    10 mail
mail IN CNAME mx.example.net.
```

```{finds}
@    IN MX  10 mail
mail IN TXT "our mail server"
```

`MX 0 .` is the way to say that a domain takes no mail. It has to be alone:

```{finds}
@ IN MX 0  .
@ IN MX 10 mx.example.net.
```

## NS and SOA

```{finds} whole
$ORIGIN example.com.
$TTL 3600
@ IN SOA ns1.example.net. admin.example.com. 1 7200 3600 1209600 3600
@ IN NS ns1.example.net.
```

```{finds} whole
$ORIGIN example.com.
$TTL 3600
@ IN SOA ns1.example.net. admin.example.com. 1 7200 3600 1209600 3600
```

```{finds} whole
$ORIGIN example.com.
$TTL 3600
@ IN SOA ns1.example.net. admin@example.com. 1 7200 3600 1209600
@ IN NS ns1.example.net.
@ IN NS ns2.example.net.
```

```{finds} whole
$ORIGIN example.com.
$TTL 3600
@ IN SOA ns1.example.net. admin@example.com. 1 7200 3600 1209600 3600
@ IN NS ns1.example.net.
@ IN NS ns2.example.net.
```

```{finds}
@ IN SOA ns1.example.net. admin.example.com. 2 7200 3600 1209600 3600
```

The answer of `dig AXFR` begins and ends with the same SOA record. That is how a transfer looks, and the checker does not complain about it.

## SRV and CAA

```{finds}
_sip._tcp IN SRV 10 5060 sip.example.net.
```

```{finds}
sip IN SRV 10 5 5060 sip.example.net.
```

```{finds}
@ IN CAA "letsencrypt.org"
```

```{finds}
@ IN CAA 0 isue "letsencrypt.org"
```

## Lifetimes and doubles

All records with the same name and type travel together, so they have one lifetime:

```{finds}
www 300  IN A 203.0.113.10
www 3600 IN A 203.0.113.11
```

```{finds}
www IN A 203.0.113.10
www IN A 203.0.113.10
```

## The file itself

A space at the beginning of a line means "the same name as above":

```{finds}
www IN A 203.0.113.10
 mail IN A 203.0.113.11
```

```{finds} whole
  IN A 203.0.113.10
```

```{finds}
www IN ADRESS 203.0.113.10
```

```{finds}
www IN
```

```{finds}
www IN A
```

```{finds}
$ORGIN shop.example.com.
```

```{finds}
@ IN TXT "google-site-verification=abc
```

```{finds}
www IN A 203.0.113.10 )
```

```{finds}
www IN TXT ( "one"
mail IN A 203.0.113.11
```
