# Use it from Python

The module is called `dnszone`. `check` takes the text of a zone and returns its problems in the order of the text:

% fresh
```pycon
>>> from dnszone import check
>>> text = """$ORIGIN example.com.
... shop IN CNAME shop.example.com
... """
>>> for problem in check(text):
...     print(problem.level, problem.message)
error The dot at the end is missing, so DNS reads shop.example.com.example.com.
```

## Where it is

`start` and `end` are positions in the text, so the marked part is a slice of it:

```pycon
>>> problem = check(text)[0]
>>> text[problem.start:problem.end]
'shop.example.com'
>>> text.count("\n", 0, problem.start) + 1    # the line
2
```

## Repairs

Where only one repair makes sense, the problem carries it in `fix`. Otherwise `fix` is `None`:

```pycon
>>> problem.fix.label, problem.fix.old, problem.fix.new
('Add the dot', 'shop.example.com', 'shop.example.com.')
```

To apply all of them, begin at the end of the text, so that the positions before it stay right:

```pycon
>>> def repaired(text):
...     for problem in reversed(check(text)):
...         if problem.fix:
...             text = text[:problem.fix.start] + problem.fix.new + text[problem.fix.end:]
...     return text
>>> print(repaired(text), end="")
$ORIGIN example.com.
shop IN CNAME shop.example.com.
```

Show the change to a person before you publish it. A repair makes the line valid, and only its owner knows whether it says what was meant.

## Records without the name of the zone

A form on a website often has the records and the domain in two different fields. Give the domain as `origin`:

```pycon
>>> [problem.message for problem in check('_dmarc IN TXT "v=DMARC1"', origin="example.com")]
['There is no “p”, so receivers treat the policy as none.']
```

## Only read the records

`parse` returns the zone with its records and the mistakes in their form:

```pycon
>>> from dnszone import parse
>>> zone = parse(text)
>>> zone.origin
'example.com'
>>> for record in zone.records:
...     print(record.name, record.type, [value.text for value in record.data])
shop.example.com CNAME ['shop.example.com']
```

`name` is the full name in small letters, without the dot at the end. `data` is the text as it stands in the file. All fields are on [the page of the
command and the module](../reference/command.md#the-module).
