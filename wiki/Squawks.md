# Squawks

Squawks is the green parrot who carries the mail in the opening [story](Story.md). He flies Diddy's reply to
[Timber](Timber.md)'s call for help back to the island, which is how Timber and friends learn that the Kongs are on
their way. That is his whole job in Diddy Kong Racing DS: he appears only in the opening cutscene, is never raced
against or played, and has a single line written about him.

| | |
|---|---|
| Type | Character (cutscene only) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Species | Parrot |
| Role | messenger in the opening story |
| Playable | no |
| Appears in | the opening story only |
| Voice | none |
| Asset IDs | model `0x0CBB`, scene `0x91` (`LEVEL_STORY.lev`) |

## In the game

Squawks shows up twice in the opening story that plays when you start a new adventure:

- In Diddy's scene, after Diddy has read Timber's letter and written back "I WILL ROUND UP THE OTHER KONGS AND BE
  WITH YOU SHORTLY.", Squawks takes the reply.
- A little later he arrives on Timber's Island, and Timber recognises him at once: "LOOK, IT IS SQUAWKS! THE LETTER
  MUST BE FROM DIDDY." Pipsy, Bumper and Tiptup cheer the news.

After that he is never seen again. He is not in any race, menu or hub, he makes no sounds, and he does not return
for the ending.

### Trivia

- Timber's line is the only place where his name appears in the game's text, in all five languages
  of the US release.
- He has his own fully animated model with a skeleton of 21 bones, yet it is on screen for only two shots.

## Unused and cut content

- His model is also listed in two unused story scene files, "story part 2" and "story part 3", which are never
  played. Whether he had more scenes planned cannot be told from the lists alone. See
  [`../unused.md`](../docs/unused.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Model** `0x0CBB` (21-node rig). Loaded only by `LEVEL_STORY.lev` (scene `0x91`, `CutStory` in ov04) and by the
  unused `LEVEL_STORY_PART2` / `LEVEL_STORY_PART3` manifests.
- **Shots.** Animated in story shots `0x0CC2` (with Diddy `0x04CB`, the letter `0x0CB8` and the pencil `0x0CBA`) and
  `0x0D08` (arrival, 3.6 s). See [`../formats.md`](../docs/formats.md) cutscene animations.
- **Text.** Only `0x0FBD` ("TIMBER: LOOK, IT IS SQUAWKS! THE LETTER MUST BE FROM DIDDY."), present in all five text
  tables of the USA ROM.
- **No object class, no sound.** There is no Squawks entry in the object table ([`../objects.md`](../docs/objects.md)) and no
  Squawks sound effect in the sound data ([`../sound.md`](../docs/sound.md)).

## See also

- [Story](Story.md), [Timber](Timber.md), [Diddy Kong](Diddy_Kong.md)
- [Timber's Island](Timbers_Island.md)
