# Carte de l'épidémie BDBV (bulletin CORC Filovirus)

Scripts qui tracent la carte des zones de santé de RDC avec cas confirmés de maladie à virus Bundibugyo, à partir des données intégrées au [tableau de bord INRB-UMIE](https://inrb-umie.github.io/BDBV2026-Epidemic_Dashboard/trends.html) (cas confirmés cumulés par zone, transcrits des sitreps de l'INSP).

- Bleu foncé : zones dont le cumul de cas confirmés a augmenté sur la période.
- Bleu clair : zones touchées avant la période, sans nouveau cas confirmé pendant la période.
- Gris : zones sans cas confirmé.
- Les trois zones au plus grand cumul sont étiquetées ; un encart situe l'emprise dans la RDC.

## Fichiers

- `carte_bdbv.py` : lecture des données du tableau de bord et version « colonne » de la carte (légende sous la carte).
- `carte_bdbv_wide.py` : version large utilisée dans le bulletin (étiquettes et légende à droite), calée sur la hauteur du bloc de chiffres. Importe `carte_bdbv.py`, à garder dans le même dossier.

## Utilisation

```bash
pip install matplotlib numpy

# version large, période du 6 nov. au 5 déc. 2026, 7,4 × 3,9 cm
python carte_bdbv_wide.py --end 2026-12-05 --days 29 --out carte.png

# à partir d'une copie locale de la page du tableau de bord
python carte_bdbv_wide.py --html trends.html --end 2026-12-05 --days 29
```

Options : `--end` (fin de période, AAAA-MM-JJ), `--days` (durée de la période), `--w` et `--h` (taille en pouces), `--out`.

La période commence au dernier rapport disponible à la date de début ou avant, et se termine au dernier rapport à la date de fin ou avant. Un « nouveau cas » est déduit d'une hausse du cumul entre ces deux rapports : une correction à la baisse par l'INSP peut donc masquer des cas.

Données : INRB-UMIE / INSP. Merci de citer la source sous la carte.
