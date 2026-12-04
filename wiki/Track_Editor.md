# Track Editor

The Track Editor is the stylus drawing screen behind every [Wish Race](Wish_Race.md). You draw a closed loop on a grid
of hexagons on the touch screen, mark a start line, and the game turns your doodle into a 3D race course floating in
the clouds, where you race [T.T.](TT.md). Tracks can be saved, loaded again later and, in the multiplayer version,
designed by each player in turn.

| | |
|---|---|
| Type | Track designer (part of the Wish Race) |
| First appearance | new in DS |
| Players | 1, or several taking turns (MP Wish Race) |
| Track length | up to 85 cells of "ink" |
| Saved tracks | up to 30 |
| Opened from | the Wish Doors in [Adventure Mode](Adventure_Mode.md); SP and MP Wish Race in [Taj's Wishes Menu](Taj_Wishes_Menu.md) |
| Asset IDs | scene `0x8A` (`LEVEL_FE_TRACK_EDITOR.lev`); cell art `0x0FB5` |

## In the game

### Drawing a track
- Draw with the stylus on the hexagon grid. Every hexagon you pass through becomes a piece of road, and the game picks
  the right straight or bend for it.
- A meter at the side is your **ink**. A track can be at most 85 hexagons long. Run out and T.T. says: "Oh dear. You
  have run out of ink! Please press the CLEAR button and draw a shorter track!"
- If you cross back over a hexagon you already drew through, the track is cut back to that point, so you can fix a bad
  stroke without starting over.
- Bring the line back to where it started to close the loop.
- **CLEAR** (or the X button) wipes the canvas.
- A **slider** on the side panel changes a setting stored with the track; the course builder uses it when it adds
  slopes, so it most likely controls how hilly the track gets.
- When the loop is closed, draw a line across any **straight** part of the track to place the start ("Now you just
  need to choose where the race begins!").
- Press the check icon to race.

### Saving and loading
After the race you can choose **Save Track**. Up to 30 tracks fit; after that you get "Sorry, there is no more space
available to save tracks." The **load** button shows thumbnails of your saved tracks; with none saved it says "Sorry,
there is nothing to load because you have no tracks saved!"

### Guided mode
In Adventure, the first three Wish Races use a step-by-step guide: T.T. lays down icons and arrows and you trace a
practice line and then a square, an L shape and a T shape (see [Wish Race](Wish_Race.md)). From the fourth on, you
draw freely.

### Multiplayer
In the MP Wish Race, players take turns being the designer. The others see "Please wait while another player designs
the track for this race..." Online, each designer has 45 seconds; if time runs out before a track is finished, a
ready-made default track is used. The races then cycle through the four sky courses.

### Tips
- The start line can only go on a straight, so leave at least one straight in your loop.
- If a stroke goes wrong, draw back over the last good hexagon instead of clearing everything.

## Differences from the N64 version
The Track Editor is new in the DS game.

## Technical details
For ROM hackers and the curious:

- **Scene** `0x8A`, class `TrackEditorScene` (ov02, ctor `0x020F2D24`, load `0x020F309C`). States:
  `StateNewTrack`, `StateDrawTrack`, `StateOutOfInk` (text `0x0FA0`), `StatePlaceStart` (`0x1063`),
  `StateTrackComplete` (`0x0F9F`), `StateLoadPicker` (`0x124A`), `StateSavePrompt` (`0x124D`), `StateNoSaveSpace`
  (`0x14E2`), `StateConfirmExit` (`0x14EC`). Free-draw prompt `0x1082`, first prompt `0x0F9E`.
- **Grid:** hexagonal cells drawn from cell art `0x0FB5` (16 cells of 16x10 pixels: 15 road shapes and a bare hex;
  see [File formats](../docs/formats.md), "Track-editor cell art"). `TrackEditorScene_AddPoint` refuses a closed loop
  (error 1), a full track of `0x55` cells (error 2) or a bad cell (error 3), and truncates the path on a revisit.
  `TrackEditorScene_IsLoopClosed`: more than 3 points and last == first.
- **Track data:** 0x24 bytes (`TrackEditorScene_EncodeTrack`): count-1, slider >> 4, start cell, then 3-bit
  directions. Copied to `0x020D1A2C` for the race (`WishTrack_Build`) and saved as save record type 5
  (`ResultsScene_SaveTrack`). `TrackEditorScene_Load` counts the save directory and blocks saving at 30 (`0x1E`).
- **Pieces:** `TrackLayout_GetPieceTypeAt` picks the piece type from the directions to the previous and next cell;
  `TrackPiece_IsGroupA` marks the straights (types 2-5, `0xE`, `0xF`, `0x16`, `0x17`, `0x1A`, `0x1B`) where a start can
  go. Slopes use `WishTrack_GetRisingPiece` / `WishTrack_GetFallingPiece` (12 slopeable types).
- **Tutorial:** `TrackEditorScene_UpdateTutorial` (ov02 `0x020F5F78`), messages `0x0FC1`-`0x0FC5`, guide dots
  sprite `0x09E8`, arrow `0x137A`; shapes at ov02 `0x02100604`.
- **Online:** `TrackEditorScene_SetTimer` with `0x546` frames (45 s at 30 per second); on timeout with no race yet,
  `TrackEditorScene_UpdateTimer` copies a default track from ov02 `0x020FEABC`. Link messages `0x26` (track data),
  `0x27` (edit events), `0x28` (next designer). Texts `0x11F8`-`0x11FB`.
- **Designer object:** `TrackEditorTT` (`0x13A`), the T.T. who talks you through it.

## Unused and cut content
- **`wish_race_test.lev`** is a test level for the Wish Race that no scene uses. See [docs/unused.md](../docs/unused.md).

## See also
- [Wish Race](Wish_Race.md)
- [T.T.](TT.md), [Multiplayer](Multiplayer.md), [Download Play](Download_Play.md),
  [Nintendo Wi-Fi Connection](Nintendo_Wi-Fi_Connection.md)
- [Options and saving](Options_and_saving.md)
