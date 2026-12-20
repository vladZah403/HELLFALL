# Модели врагов (по желанию)

Сейчас все враги вылеплены в коде (`tools/make_monsters.py`) и нарисованы
пиксельными листами: 8 сторон × 12 кадров. Если появится модель `.glb`, она
встанет вместо глины: Godot снимет её с 8 сторон, а кадры переведутся в
пиксели той же палитры. Размер клетки и рост в игре не меняются.

Куда класть: `assets/models/<имя>.glb`.

Генератор: любой text-to-3D (Meshy, Tripo, Rodin). Для человекоподобных
(стрелок, охотник, громила, страж) включить авто-риг и добавить анимации
ходьбы и удара, сохранить в `.glb` вместе с анимациями. Мотылёк и ползун
можно без рига, позы я сделаю сам.

Общий хвост у всех промптов:

> Single character, full body, neutral standing pose facing the camera.
> Game-ready low-poly model, under 20k triangles, hand-painted textures,
> dark industrial sci-fi horror, retro 90s shooter enemy. No base, no text,
> no background.

| Файл | Кто | Рост | Клетка, px | Промпт (плюс общий хвост) |
|---|---|---|---|---|
| crawler.glb | ползун | 0,8 м | 52×42 | A low six-legged alien crawler the size of a big dog. Insect-like body under a split bone-white carapace, thin black jointed legs, small head with mandibles and glowing orange eyes. |
| shooter.glb | стрелок | 1,8 м | 60×68 | A human sealed inside a bulky, dirty orange containment suit with a round glass helmet and a glowing cyan visor. The right arm is replaced by a heavy energy discharge cannon with glowing cyan coils; the left arm is a normal gloved hand. |
| hunter.glb | охотник | 1,75 м | 64×74 | A lean, hunched humanoid predator bent forward, long thin limbs, purple-grey leathery skin, a mask of bone over its face with glowing red eye slits, long curved bone blades instead of hands. |
| brute.glb | громила | 2,2 м | 88×92 | A massive walking furnace: heavy iron body with an open furnace grate in the chest glowing with fire, huge hydraulic press blocks for fists, short thick legs, rusty dark metal with worn yellow hazard stripes, rivets and embers. |
| moth.glb | мотылёк | 0,95 м, крылья 2 м | 72×52 | A giant flying insect monster: dried mummified husk of a body, a hanging segmented belly, four torn dark violet membrane wings, hooked claws, small head with glowing green eyes. Hovering pose with wings spread (вместо standing pose). |
| warden.glb | страж ядра, босс | 3,3 м | 136×136 | A towering boss: a giant skeleton of bone grown through the wreck of a broken reactor. A cracked metal ring, broken at the top, stands behind its back glowing orange; a burning orange-white core glows inside the cage of its ribs; a long eyeless skull with a slit of fire; long arms with claws. |
