# Sound Recorder

The Sound Recorder uses the DS microphone to record your own voice (or any noise) and swap it in for five of the game's sound effects. For example, you can make your racer shout your own catchphrase whenever they fire a weapon or overtake someone. You buy it from [Taj](Taj.md) for 50 [Rare Coins](Rare_Coin.md), and it then appears under **Personalize Game** in [Taj's Wishes Menu](Taj_Wishes_Menu.md).

| | |
|---|---|
| Type | Mode / tool |
| First appearance | New in DS |
| Unlock | 50 coins in Taj's Wishes Menu (Unlockables) |
| Sounds you can replace | Fire Weapon, Hit by Weapon, Win Race, Lose Race, Overtake |
| Recording length | About 2 seconds |
| Storage | Up to 6 saved recordings |
| Asset IDs | object `0xF3`; save record type 2; in-race assets `0x10FA`-`0x10FE` |

## In the game

Open Personalize Game, then Sound Recorder, and choose which sound to replace:

| Slot | Plays when... |
|---|---|
| Fire Weapon | you fire a weapon |
| Hit by Weapon | you get hit |
| Win Race | you win |
| Lose Race | you lose |
| Overtake | you pass someone |

The recorder screen has four buttons:

- **Record**: speak into the microphone. The game turns the music down while it listens and draws the sound as a waveform on the screen.
- **Play**: hear the new recording, or the current sound if you have not recorded yet.
- **Save**: keep the recording for this slot.
- **Reset**: delete your recording and go back to the original sound. The game asks first.

The game tidies each recording for you. It cuts the silence at the start and end and evens out the volume. If you barely made a sound you get "RECORDING TOO QUIET". If nothing was recorded, the game keeps the default sound.

Your sounds play in races, Wish Races, battles, Token Tussle and Silver Coin Challenges. They do not play in Time Trial.

Recorded sounds are saved items, so you can play them back, mark them or send them to nearby friends from the data browser in the Options menu. See [Options and saving](Options_and_saving.md).

Tips:

- Speak close to the microphone (between the screens) and keep it short. The clip is only about two seconds long.
- The Taj torch challenge and the scratch card on [Timber's Island](Timbers_Island.md) also use the microphone, but for blowing, not recording.

## Differences from the N64 version

The N64 had no microphone, so this is new in DS.

## Technical details

For ROM hackers and the curious:

- **Object:** `SoundRecorder` (object `0xF3`, ARM9 `0x020507F0`), opened from the Wishes scene page 9.
  - Its states: `SoundRecorder_StateMain`, `_StateRecord`, `_StatePlay` and `_StateDeletePrompt` (text `0x149C`).
  - Buttons come from the table at `0x0209A0F4`. Button texts are `0xB34`-`0xB37`.
  - The waveform is 128 columns drawn over two 64 x 64 canvases (`SoundRecorder_PlotSample`).
- **Unlock:** shop item 18, misc flag `0x40000`.
- **Recording:**
  - `SoundRecorder_StateRecord` calls `Mic_StartRecording(8000, 16000)`: 16,000 signed 8-bit samples, which is 2 seconds if the first argument is the rate in Hz.
  - `Mic_FinishRecording` trims silence and normalises the gain.
  - `SoundClip_Pack` packs the samples to 6 bits: 16,000 x 6 / 8 = 12,000 bytes = `0x2EE0`, exactly the size of a type-2 save record.
- **Status texts:** `0x14B2` (too quiet), `0x14B1` (no voice, default kept).
- **Storage:** save record type 2, 6 slots of `0x2EF8` bytes from offset `0x2D600`. The five chosen record IDs live in the system save at `+0x50C`, which is the table at `0x020D19C8`.
- **Loading:** `RootScene_Update` (`0x02046D20`) loads the five sounds as assets `0x10FA`-`0x10FE` (`AssetCache_Add(2, id, ...)`; `SaveRecord_Decode` unpacks them).
  - This happens for races, Wish Races, Token Tussle, battles and Silver Coin challenges.
  - In Time Trial (byte `0x027E0B90`) the same branch loads ghosts instead.
- **Playback:** `CustomSound_GetDefaultSE` (`0x02040AB8`) maps the five slots to the effects 7, 8, 205, 10 and 11. `SeOverride_Register` then swaps them in from `RaceScene_Ctor`, `TokenTussleScene_Ctor`, `RaceFinish_Update` and `SoundRecorder_StatePlay`.
- **Microphone setup:** `Mic_Open` (gain 3) is also called by every hub, for the blowing puzzles.

## Unused and cut content

[docs/sound.md](../docs/sound.md) and [docs/unused.md](../docs/unused.md) list three recorder-related effects that never play:

- `SE_start_record` and `SE_end_record` are never loaded, so recording starts and stops silently.
- `SE_win_race` is loaded but never played.

## See also

- [Taj's Wishes Menu](Taj_Wishes_Menu.md), [Billboard Editor](Billboard_Editor.md)
- [Options and saving](Options_and_saving.md), [Music](Music.md), [docs/sound.md](../docs/sound.md)
