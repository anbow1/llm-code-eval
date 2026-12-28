# Visual review of the reference (M2A2 Bradley, front-left three-quarter view)

Vehicle length 6.55 m. All sizes below are fractions of that length unless stated. Colours are approximations of the olive/drab paint in the photo (RGB-ish olive #5b6044 to #6c7050), tan/beige on the open hatch interiors (#a89570), dark rubber, muddy brown.

## Shapes seen

1. Upper front glacis, left and right two large angled plates with raised centre ridge, ~0.42 L long, ~0.35 L wide each, light dusty olive green, covered in dozens of small ERA/bolt tiles.
2. ERA tiles / bolt rows on the glacis: ~10 rows x ~7 per plate, each tile ~0.03 L, slightly lighter olive with dark bolt heads and streaks below.
3. Central raised spine dividing the two front plates, ~0.42 L long, 0.01 L wide, olive with beveled edges.
4. Front lower nose plate (beneath glacis), ~0.35 L wide, ~0.08 L tall, dark olive with mud, carries towing shackles.
5. Two rounded cylindrical front towing-eye mounts / bumper bosses, one each side, ~0.09 L diameter, olive with mud, at x ~ +0.45 L.
6. Four U-shaped towing shackles / clevises (two per boss), ~0.05 L tall, olive green with rusty pins.
7. Lower rectangular towing bracket plate between the bosses, ~0.14 L wide, ~0.05 L tall, olive with bolts.
8. Rounded curved mudguards over front of each track, ~0.13 L long, ~0.11 L wide, smooth olive, dusty.
9. Headlight boxes open toward front, left and right at the top corners of the glacis, ~0.06 L tall, ~0.045 L wide, dark olive.
10. Round white headlamp inside each box, ~0.018 L diameter, glass with reflector.
11. Orange/amber round turn signal above the headlamp in each box, ~0.02 L diameter, translucent orange.
12. Headlamp wiring conduit / cable looping below and behind each box, dark rubber/black.
13. Vertical upper side armour (sponson) panels along the left side, ~0.55 L long, ~0.18 L tall, olive with vertical seams and rows of bolts, sloping front corner.
14. Triangular front corner plate of the upper side armour with small square cut-out/handle recess, ~0.11 L long, ~0.14 L tall, olive.
15. Lower side skirts in four or five bolted panels, ~0.55 L total, ~0.16 L tall, olive with dust streaks and rusty drips.
16. U-shaped lift handles on each lower skirt panel, ~0.04 L wide, olive, one centre per panel.
17. Small triangular bracket / tie-down loops along bottom of skirts, ~0.02 L, olive with rust.
18. Six double road wheels per side, ~0.093 L diameter (0.61 m), dished olive steel rim with dark rubber tyre and central hub cap with bolts.
19. Track links around the wheels, ~0.53 m wide (0.081 L), dark brown-black muddy steel with rubber pads and visible pin ends; ~0.10 L of track visible along the ground.
20. Drive sprocket at front (behind mudguard) and idler at rear, slightly higher than road wheels, ~0.10 L diameter, toothed, muddy steel.
21. Driver's hatch area at front-left of hull roof, ~0.13 L square, closed olive hatch with vision blocks and grab handles.
22. Engine deck grilles on front-right hull roof, ~0.25 L by ~0.20 L, dark slatted grilles set into olive deck.
23. Turret main body, angular welded box, offset slightly right, ~0.40 L long, ~0.42 L wide, ~0.22 L tall, olive green with beveled plates.
24. Turret front cheek plates (angled sides of the gun mantlet), ~0.14 L long, dark olive.
25. Gun mantlet, ~0.09 L square, olive with bolted collar around the barrel.
26. 25 mm gun barrel, thin dark brown/black tube ~0.36 L long from mantlet, ~0.008 L diameter, with perforated muzzle brake ~0.025 L long.
27. Big arched open hatch (commander/gunner round hatch hinged forward) on turret front-left, ~0.20 L tall, ~0.17 L wide, olive outside and tan/beige inside with inner handle and latches.
28. Raised rectangular tan/beige sight housing behind the arch, ~0.14 L wide, ~0.16 L tall, with dark glass vision window and pale frame.
29. Curved tan/beige arched roof hatch or shield behind the sight, ~0.13 L tall, ~0.12 L wide, tan with dark opening.
30. Tall rectangular antenna mount box on turret right-rear, ~0.07 L wide, ~0.16 L tall, olive with a thin vertical whip antenna rising ~0.45 L above it.
31. Large box-shaped rear turret bustle / TOW missile launcher folded against the left side, ~0.22 L long, ~0.12 L wide, ~0.17 L tall, olive with rounded front corner, hinges and latches.
32. Small round commander's periscope / cupola lid behind the antenna mount, ~0.07 L diameter, olive/tan.
33. Front smoke grenade launchers, small cluster of angled tubes on turret sides, ~0.05 L, olive.
34. Turret rear stowage baskets / racks with folded netting and boxes, ~0.15 L long, olive brown.
35. Rear hull ramp with rectangular access door, ~0.30 L wide, ~0.32 L tall, olive, seen from the rear view.
36. Rear hull top stowage and engine exhaust grilles, ~0.20 L across, dark olive.

## Surface notes
- Paint is a desaturated olive drab, dusty/lighter on upward sloping surfaces, streaked vertically with white mineral deposits and dark rust below bolts on the side armour.
- Heavy dried brown mud on the lower hull, front nose, sprocket teeth and track pads; mud is baked into the surface, not separate plates.
- Front glacis has dense small black bolt/ERA fastener dots in a regular grid with dark streaks running downslope.
- Upper turret bustle and open hatch interior show a warmer tan/sand colour.

## Round 1 (compare.png, side.png)
1. Surface: model is uniform clean olive with no mud, dust or streaks, while the photo has heavy brown mud low down and pale streaks on the side. Root cause found: the generated `col` array with mud/dust/streaks was never assigned into `base[:rv]`, so 80% of the paint image stayed flat olive.
2. Turret front-left hatch: our hatch is a flat dark disc; the photo has a large open arched hatch with tan interior, thick rounded olive rim and inner handle.
3. Front nose: our lower front is a plain flat slab with thin towing eyes; the photo has rounded fender humps, big paired towing bosses and heavy U-shackles with mud caked around them.
4. TOW launcher: our launcher is a long flat box reaching past the turret rear; the photo shows a shorter, taller boxy launcher with two round tube ends and hinge brackets on the turret left.
5. Side armour and ERA: our ERA tiles are too many and too small with clean faces; the photo has larger, more irregular tiles with dark gaps, plus strong vertical white/rust streaks and panel seams on the upper side.

## Round 2 (compare.png, detail.png)
1. Glacis ERA plates: our tiles look like rounded pills with wide gaps, caused by `small_box` scaling a unit bevel box whose bevel is a percentage of the 12 mm thickness; photo has flat, tightly fitted square plates with rows of tiny black fasteners.
2. Surface streaks: brown vertical stripes are too strong and evenly spaced over the nose and side; photo has pale dusty olive paint overall, patchy crusty mud only low down, and thin short streaks under bolt lines.
3. Turret front: our gun cheeks are huge blocky angular slabs; photo has a slimmer sloped front with a narrower mantlet hood, tapered cheek plates and a thicker dark gun collar.
4. Commander's hatch: ours is a small tan ring tucked behind the launcher; photo has a much larger open D-shaped hatch with a wide tan inner face and thick olive rim, tilted back and clearly visible from the front-left.
5. Nose towing bosses: ours are oversize smooth drums that swallow the shackles; photo shows two smaller rounded bosses with heavy U-shackles hanging clear and mud packed around the lower edges.

## Round 3 (compare.png, detail.png)
1. Commander's hatch: only a tan arch ring pokes out of the turret roof; the door is buried inside the turret and its tan lining faces away from the camera. Photo shows a full open D-shaped door with tan interior and dark recess facing forward-left.
2. Surface too clean: weakening the streaks and raising the base olive removed nearly all dirt; photo has crusty dark mud on the lower nose, sprockets and wheels, plus pale vertical mineral stains on the side armour.
3. ERA plates: now flat and tight, but perfectly regular and clean, reading like graph paper; photo has uneven grime, darker panel borders and denser fastener dots.
4. Turret front and gun: cheek blocks and mantlet hood still read as simple boxes; photo has stepped sloped plates around a thicker dark gun sleeve with angled smoke launchers projecting clear.
5. Nose towing bosses: reduced too far, so the rounded humps and U-shackles barely show; photo has solid protruding bosses with thick dark shackles hanging in front and mud buildup around them.

## Round 4 (compare.png, detail.png, side.png)
1. Surface coverage: dirt stays below 0.9 m, so glacis, nose and upper side armour look clean; photo has crusty mud up to ~1.3 m on the nose and skirt bottom, plus pale mineral drips and brown dust up to 2.0 m on the side.
2. Open hatch: tan arch is small and flat with a grey disc inside; photo has a wider, deeper open D-shaped door with a thick tan inner wall, dark lower opening and interior fittings.
3. Side armour and skirts: our side is a flat unbroken rectangle with one seam and identical square bolt rows; photo shows stepped upper/lower side panels, uneven vertical stains and a ragged mud-crusted skirt edge.
4. TOW launcher: ours reads as a plain tall cube on the turret side; photo has a lower, longer rounded pod with a stepped outer door, two circular tube ends and hinge brackets.
5. Glacis ERA field: our tiles fill the whole slope evenly like graph paper; photo has larger grimy plates with dark borders, a raised central spine and a clear clean strip beside the headlights.

## Round 5 (compare.png, detail.png, side.png, ref_2.png)
1. Open commander's hatch: still a small pale horseshoe with a flat grey disc blocking the middle; photo has a much larger D door tilted steeply back, with a full tan inner face, dark fittings at the top and a deep dark opening at the bottom.
2. Sight box and second arch: photo has a tall tan rectangular sight housing immediately behind the hatch plus a second open tan arched hatch behind that; ours has only a low plain box and one thin arch.
3. Front corner and lower nose: our front fender is a bulbous smooth belly and the lower nose is a blank slope; photo has an angular faceted corner over the front wheel, a stepped lower nose plate and clearly separate round towing bosses with hanging U-shackles.
4. TOW launcher front: our two large round tube ends read as eyes on a pale box; photo shows a closed rounded vertical door face with a vertical seam and latches, no exposed circles from this angle.
5. Surface weathering: upper side wall, glacis and turret are too clean and uniform, while the skirt mud is a flat brown band; photo has long vertical dark drips from the upper rail, grime in every plate seam, pale dust on upper edges and ragged crusty mud on the skirt.

## Round 6 (compare.png, detail.png)
1. Surface streaks: the new dark streaks read as wide diagonal wavy stripes across the nose, glacis and hull roof; photo has fine mottled dirt with narrow irregular drips mainly on the vertical side walls.
2. Open hatch interior: the tan D face is a flat pale plaque with two dark oval spots; photo has a deep shadowed cavity along the top of the D, a thicker worn tan rim and small steel brackets.
3. Rear arched sight shield: our second tan arch is hidden behind the commander's hatch so only a plain tan box shows; photo shows a tall open tan arch clearly above and behind the open hatch.
4. Lower nose and shackles: the round bosses and U-shackles are still crowded against a flat dark band; photo shows four separate dark shackles hanging in front of two distinct round bosses with mud around them.
5. General grime: ERA plates and turret/launcher paint still look clean and uniform with crisp seams; photo has dirt packed into every seam, rusty halos around bolts and uneven dusty patches on all upper surfaces.

## Round 7 (compare.png, detail.png, rear.png)
1. Rear ramp: a thick black L-shaped void frames the ramp and the personnel door is a flat uniform grey slab; photo/actual vehicle has a fitted olive ramp in a shallow frame with a clearly olive recessed door and thin dark seam.
2. Lower nose and fenders: our front is one smooth broad sloping wedge with four thin U-shackles sitting on it; photo has a stepped lower nose plate, distinct recessed towing pockets and fuller rounded fender humps over the front wheels.
3. Commander's hatch and rear arch: the open tan D still reads as a flat pale plaque with two dark spots, and the second tan arch barely clears the hatch silhouette; photo shows a deep shadowed hatch cavity and a tall tan arch clearly above and behind it.
4. Overall weathering: glacis ERA, turret, launcher and upper side are still pale and clean with crisp seams; photo is darker olive with dusty mottling, grime in seams and heavier ragged mud on the lower nose and skirts.
5. Side skirt detail: the row of lower skirt tie-down scoops is too small and dark, and the side armour reads as a flat rectangle; photo has larger rounded scoop handles and stronger stepped panel lines with vertical stains.

## Round 8 (compare.png, detail.png, rear.png)
1. Commander's hatch: although the inner cavity and second arch now read, the D door is still smaller and more upright than the photo's large, steeply tilted hatch with a thick olive rim and dark lower opening.
2. Front nose: our lower nose still reads as one smooth broad face with a brown band; photo has a clear stepped horizontal lip above the towing bosses and deeper dark recesses around the four shackles.
3. Glacis ERA field: our tiles are still a very even graph-paper grid with crisp dark gaps; photo has slightly uneven, dirtier plates with softer, narrower seams and patchy dust across them.
4. TOW launcher front: our launcher pod still reads as a tall plain box from the front-left; photo has a lower rounded door face with a central vertical seam, latches and hinge brackets.
5. Rear upper deck: the newly cleaned rear ramp is solid but the rear deck and bustle are bare; real vehicles carry an exhaust grille and tie-down fittings there, and the side skirt handles now need a lighter worn edge to match the photo.
