# Recording guide: A + B rig, voiceover at home

Gear: iPhone 14 Pro (camera), DJI Mic Mini (voiceover only). Faceless: hands and drink only. No mic in the shop.

- **Rig A, table mount:** mini tripod or clamp, phone vertical, cup at about 45°. Used for most of the video.
- **Rig B, handheld:** only for the 2-second first-sip hook, plus storefront and receipt shots.

```
0-2 s    B handheld   first sip in motion             ← hook
2-7 s    B / A        receipt · menu · cup on table
7-22 s   A table      pearls · tea pour · second sip  ← scorecard frames 1-4
22-27 s  A table      hold shot of the cup            ← Index + stamp
27-30 s  A table      same hold shot                  ← leaderboard end card
```

---

## 1. Before you leave (5 min)
- [ ] Phone charged, 10+ GB free, lens wiped.
- [ ] Settings > Camera > Record Video: **4K 30**, **HDR Video OFF**. Turn **Macro Control ON**.
- [ ] Pack the mini tripod or clamp and a napkin (to wipe condensation).
- [ ] Open `templates/episode_script.md`. Fill in the shop, city and episode number.

## 2. At the counter
- [ ] Order the **control** (classic boba milk tea: same sugar, ice and size every time, e.g. 50% sugar, regular ice, regular size) and the **signature**.
- [ ] Note size (oz), price before tip, sugar and ice. Snap the menu board and the receipt (handheld, **2x lens**, no faces).

## 3. At the table: shoot order matters
The hook has to be your **real first sip**, so set up everything before you taste.

1. **Set up Rig A.** Window light from the side if you can. Phone at about 45°, **2x lens**, cup in the centre, background shop blurred. Long-press the cup to **lock focus and exposure** (AE/AF Lock).
2. **Clean hold shot, 10 s (A).** Untouched cups with condensation. This is your 22-30 s background.
3. **First sip, handheld (B).** Hold the phone at chest height and film your other hand lifting the control cup up and out of frame (or the straw punch). Start recording 2 s before you move. **Taste for real.** You only get one first sip, so make it count. Do 2 more takes for backup.
4. **Pearl close-up (A or B).** Lift pearls on the straw or a spoon, 10-15 cm from the lens; Macro kicks in. Look at the pearls' chew and colour.
5. **Swirl or pour (A).** Switch to **4K 60** for this one (lets you slow it down), swirl the cup, then switch back to 30.
6. **Second sip (A).** The cup leaves the frame and comes back.
7. **Signature drink.** Repeat steps 3-6 quickly (shorter is fine).
8. **Storefront on the way out (B).** Use **Action Mode** while walking, sign only, no people.

## 4. Before you leave the shop: score it
While the taste is fresh, type into Notes:
```
control:   pearls __/30  tea __/30  sweetness __/20  value __/20
signature: pearls __/30  tea __/30  sweetness __/20  value __/20
verdict line: ________
```
Optional for the data angle: wait time in minutes.

## 5. At home: log, render, voiceover

### Log + render
- [ ] `bi.add_drink({...})` for both drinks (or tell Claude the numbers).
- [ ] Render the scorecard frames and end card with `render.py` (built once the theme is picked).

### Voiceover (DJI Mic Mini)
**Best quality:** receiver + **Lightning adapter** plugged into the iPhone (24-bit). Bluetooth straight to the phone works without the adapter, but it's 16-bit and needs a third-party app, not the Camera app. If your box didn't include the Lightning adapter, test Bluetooth once against the adapter route before buying.

- [ ] Quiet room. A closet full of clothes or a blanket over your head and phone kills the echo.
- [ ] Clip the transmitter about 15-20 cm from your mouth. Noise cancellation: **Basic** in a quiet room (Strong can sound processed). You set it in the Mimo app; it's locked to Strong over direct Bluetooth.
- [ ] Record with **CapCut > Audio > Voiceover**, one line at a time, 3 takes each. Do a 5-second test and listen back with headphones first.
- [ ] **"Certified!"**: same words, same energy, same pitch every episode. Record it fresh each time but match your best take. Keep that take as a reference in `audio/certified_reference.m4a`.

### Edit (CapCut, 9:16)
- [ ] Lay the clips on the timeline in the order shown at the top.
- [ ] Scorecard frames 1-5 as overlays at 7 s / 12 s / 16 s / 19 s / 22 s; the end card at 27 s.
- [ ] VO on its own track. Keep in-shop sound (ice, straw punch, sip) underneath at about **-20 dB** for texture.
- [ ] Auto-captions on. Keep text out of the bottom ~300 px and the right edge (Shorts buttons).
- [ ] Title: `Boba Index: <Shop>, <City> <ST>. Certified?`

## 6. One test per episode
Change one thing at a time and compare stayed-to-watch:
- Ep 1-2: handheld sip hook (baseline).
- Ep 3: straw-punch hook instead.
- Ep 4: overhead table angle instead of 45°.

## Kit to buy (if missing)
| Item | Why | Approx. |
|---|---|---|
| Mini tripod with phone clamp | Rig A | $15-25 |
| DJI Mic Mini Lightning adapter | 24-bit VO through the receiver | check DJI store |
