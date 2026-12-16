# Los sonidos de Trumpzilla

Aquí van los `.mp3` (o `.wav`) de Trumpzilla. Cada vez que aparece o se encuentra con otro
monstruo (la lucha con Godzilla, el baile con NefanyaMuto) suena uno al azar, nunca el mismo
dos veces seguidas. Basta con dejar o quitar archivos aquí: la lista se relee en cada sonido.

En TouchDesigner, copia la carpeta `sonidos/` junto a `sprites/`, en la de los scripts
(`src/sonidos/trump/`). Ver `docs/MONTAJE_FASE38.md`.

Suenan con delay y reverb (`son_trump_fx`, fase 38 v7): `Delaytrump`, `Tiempodelay` y
`Feedbackdelay` para el delay; `Reverbtrump` y `Salareverb` para la reverb, en la página
Monstruos. Con `Delaytrump` y `Reverbtrump` a 0, suenan tal cual.
