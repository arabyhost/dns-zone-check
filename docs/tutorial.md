# Tutorial: repair a broken zone

A company moves its domain to a new provider. Somebody copied the records into a file by hand, and it has five mistakes. Some name servers would
refuse it, and others would load it and lose mail without a word. You will find the mistakes and repair them. It takes about ten minutes.

[Install](install.md) the command first. Then download {download}`example.zone <example.zone>`, or save this text under that name:

% fresh
```{literalinclude} example.zone
:language: none
:caption: example.zone
```

## 1. Look

```console
$ dns-zone-check example.zone
example.zone:9:22: error: The dot at the end is missing, so DNS reads mail.example.com.example.com.
example.zone:11:1: error: There may be only one SPF record for a name. With two, receivers use neither.
example.zone:12:27: error: Without quotation marks a semicolon starts a comment. DNS sees nothing after “v=DMARC1”.
example.zone:14:19: error: “203.0.113.300” is not an IPv4 address.
example.zone:15:13: error: A name with a CNAME can have no other record, and this one also has A.
```

Each line has the file, the line, the column, and a sentence that says what will happen. Go through them from top to bottom.

## 2. The dot

Line 9 says where mail for the domain goes. In a zone file a name without a dot at the end is short for a name inside the zone, so `mail.example.com`
means `mail.example.com.example.com`. Add the dot:

% line: example.zone 9
```none
@       IN  MX    10 mail.example.com.
```

`mail` alone would be right too. That is what the short form is for.

## 3. Two SPF records

SPF says which servers may send mail for the domain. Lines 10 and 11 are both correct, but a domain may have only one such record. With two, receivers
treat the domain as if it had none. Somebody added the newsletter service and did not see that a record was there. Put both into line 10, and delete line 11:

% line: example.zone 10 11
```none
@       IN  TXT   "v=spf1 mx include:_spf.example.net include:newsletter.example.org ~all"
```

## 4. The semicolon

A semicolon begins a comment. So DNS reads the DMARC record as `v=DMARC1`, without the part that says what to do with forged mail. The text needs
quotation marks:

% line: example.zone 11
```none
_dmarc  IN  TXT   "v=DMARC1; p=quarantine"
```

Look again. Two mistakes are left, one line higher than before, because a line is gone:

```console
$ dns-zone-check example.zone
example.zone:13:19: error: “203.0.113.300” is not an IPv4 address.
example.zone:14:13: error: A name with a CNAME can have no other record, and this one also has A.
```

## 5. The address

The parts of an IPv4 address go up to 255. Only the company knows the right number. In this example it is:

% line: example.zone 13
```none
mail    IN  A     203.0.113.30
```

## 6. The CNAME

`www` is an alias of the domain and has an address too. That is not allowed, and name servers differ in what they do with it: some refuse the whole zone. The
alias is enough, so delete the last line:

% line: example.zone 14 15
```none
www     IN  CNAME @
```

## 7. Ready

```console
$ dns-zone-check example.zone; echo "ended with $?"
ended with 0
```

No news is good news. The command ends with 0, and with 1 when there is an error, so a script can decide by itself:

```shell
dns-zone-check example.zone && echo "publish it"
```

From here:

- [Get your own zone as a file](howto/export.md).
- [Check every change before it goes live](howto/before-deploy.md).
- [What the command cannot know](limits.md).
