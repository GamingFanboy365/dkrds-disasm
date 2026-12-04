# Banjo and Conker

Banjo the bear and Conker the squirrel were two of the eight racers in the original N64 Diddy Kong Racing. They are
not in Diddy Kong Racing DS. Their places in the line-up and in the story went to [Tiny Kong](Tiny_Kong.md) and
[Dixie Kong](Dixie_Kong.md), and nothing of either character is left in the DS game's data.

| | |
|---|---|
| Type | Characters (N64 only) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| In DS | removed; replaced by Tiny Kong and Dixie Kong |
| Leftovers in the DS data | none |
| Asset IDs | none |

## In the game

You will not meet them anywhere. The DS character list has ten main racers: Tiptup, Pipsy, Diddy, Tiny, Bumper,
Timber, Dixie, Krunch, Drumstick and T.T. (the last two must be unlocked), with Taj and Wizpig as further unlockable
extras. In
the opening [story](Story.md), Diddy promises to "ROUND UP THE OTHER KONGS" and leaves with Tiny and Dixie.

## Differences from the N64 version

- The two of them are gone from the character select and from the opening story; Tiny and Dixie fill the two free
  places, so the main roster still has ten racers.
- They were not just hidden. No model, sound or picture in the game is tied to them, and their names are not in the
  game's text, not even in a debug or leftover string.
- By the time of the DS game, both characters belonged to Microsoft, which had bought Rare in 2002.

## Technical details

For ROM hackers and the curious:

- **Text.** Neither name appears in any text table of either release (assets `0x030A`-`0x030F`, five languages in USA,
  six in EUR), whether searched as plain ASCII or UTF-16.
- **Assets and code.** No decompressed asset and no code module contains either name.
- **Roster.** The DS character-name strings run `0x0BDC`-`0x0BE5` in the order Tiptup, Pipsy, Diddy, Tiny, Bumper,
  Timber, Dixie, Krunch, Drumstick, T.T.; Taj and Wizpig are `0x0F51` and `0x0F52`.
- This is also recorded in [`../unused.md`](../docs/unused.md).

## See also

- [Tiny Kong](Tiny_Kong.md), [Dixie Kong](Dixie_Kong.md), [Diddy Kong](Diddy_Kong.md)
- [Differences from N64](Differences_from_N64.md), [Story](Story.md)
