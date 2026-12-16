Lights
======

From `./config/common.yaml`:

```yaml
--8<-- "config/common.yaml:lights"
```

The Fallout sign
----------------

`sign1`-`sign3` (tag `sign`) flicker like a candle for the whole game: the
`show_player` in `config/common.yaml` plays `shows/candle.yaml` once per
light, each at its own speed so they drift apart. In attract, the attract
light show drives them.
