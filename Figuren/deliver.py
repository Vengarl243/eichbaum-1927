from pathlib import Path
import json
from zipfile import ZipFile, ZIP_DEFLATED
P=Path('../Edition')
assets=['factory_brick','brick_wall_07','brick_wall_11','clay_roof_tiles_03','clay_roof_tiles','grey_roof_tiles','cobblestone_floor_05','cobblestone_03','large_sandstone_blocks','grey_plaster_02','old_sandstone_02','grass_path_2','leaf_scattered_gravel','oak_wood_planks','tree_small_02','kloofendal_38d_partly_cloudy_puresky']
credits=[]
d={}
for catalog in ('models','textures','hdris'):d.update(json.load(open(catalog+'.json')))
for a in assets:
 entry=d[a];credits.append(entry['name']+' · '+', '.join(entry.get('authors',{}))+'\nhttps://polyhaven.com/a/'+a)
doc="""EICHBAUM · MANNHEIM UM 1927
Fassung mit überarbeiteter Belegschaft, Fuhrleuten und Pferdebeleuchtung

Ansichten und Bedienung
Eichbaum_1927_Edition.html in einem aktuellen Browser mit WebGL 2 öffnen.
Das Modell läuft offline. Lediglich der externe Quellenlink benötigt das Netz.
Linke Maustaste zum Drehen, rechte zum Verschieben, Mausrad zum Zoomen.
Mit den Ziffern 1 bis 9 oder den Schaltflächen wechselst du die Ansicht.
Am Touchscreen mit einem Finger drehen, mit zwei Fingern zoomen und verschieben.

1  Gesamtwerk              5  Sudhaus
2  Käfertaler Straße       6  Hof und Remise
3  Direktorenvilla         7  Draufsicht
4  Bierfuhrwerk            8  Bierkutscher
                           9  Belegschaft

Eichbaum_1927_Edition.blend ist die ausführliche Fassung für Blender 5.3.1.
Sie enthält acht Kameras, eingepackte Texturen, Umgebungslicht, eine
vereinfachte Stadtkulisse und zwei Dampffahnen. Die feinen Mähnen- und
Fesselhaare beim vorderen Gespann sind als Kurven modelliert. Für die
berechnete Beleuchtung in Blender die gerenderte Ansicht oder F12 wählen.

Eichbaum_1927_Edition.glb enthält das Werksareal mit den acht Pferden
und vier Wagen. Das GLB und die HTML-Fassung verwenden leichtere Bäume
und vereinfachte Materialien. Stadtumgebung, Dampf und einzelne Haarfasern
sind in diesen beiden Fassungen ausgespart. Die HTML-Datei nutzt zusätzlich
ein eigenes Umgebungslicht und eine komprimierte Kopie des Modells.

Die acht PNG-Dateien sind direkte Renderbilder der Blender-Szene.
Sudhaus.png und Villa.png zeigen die unterschiedlichen Fenstertypen.
Gespann.png zeigt die Pferde vor der Toreinfahrt. Kutscher.png und
Belegschaft.png zeigen die überarbeiteten Figuren. Die Browseransichten
4, 8 und 9 verwenden jeweils eine auf die Nahaufnahme abgestimmte Schattenkarte.

Historische Grundlage
MARCHIVUM · STADTPUNKTE Mannheim · Neckarstadt Ost, Alte Brauerei
https://www.marchivum.de/sites/default/files/2018-04/NST_Ost_Brauerei.pdf
Die unterste Abbildung zeigt die Eichbaum-Brauerei im Jahr 1927.

Das Außenmodell folgt der Silhouette und der Anordnung der markanten Bauten
in dieser Ansicht. Maße und verdeckte Bereiche sind angenähert. Baustoffe,
Fensterprofile, Kesselansichten, Beleuchtung, Pferdetypen, Geschirre, Kleidung,
Fahrdraht, Umgebung und Vegetation sind freie gestalterische Ergänzungen.
Die Szenen direkt hinter den Fenstern bilden nur die sichtbaren Ausschnitte
ab. Es gibt keine begehbaren Innenräume. Die Gespanne sind statisch.

Kleidung und Figuren
Die Arbeitsjacken, Schirmmützen und Schürzen orientieren sich auch an einer
historischen Aufnahme der Verladung bei Haake-Beck in Bremen in den 1920ern.
Diese dient als zeitlicher Vergleich. Die Ausführung der Eichbaum-Kleidung,
die Gesichter und die Arbeitsszenen sind frei interpretiert.
https://wkgeschichte.weser-kurier.de/nicht-auf-leisen-sohlen-die-pferdekutschen-von-haake-beck/

Grundmodelle für Körper, Köpfe und Stiefel von Mint, CC0
https://mint.gg/free-3d-models/old-man-sitting-on-bench
https://mint.gg/free-3d-models/realistic-bearded-man
https://mint.gg/free-3d-models/old-man-in-suit
https://mint.gg/free-3d-models/bearded-man-head
https://mint.gg/free-3d-models/european-man-head
https://mint.gg/free-3d-models/realistic-old-man

Die Figuren wurden neu kombiniert und für die Szene angepasst. Bei den
Kutschern sind u. a. Hosen, Jacken, Handschuhe und Mützen neu modelliert.
Die 15 stehenden Figuren und die vier Kutscher sind statisch.

Verwendete Modelle und Materialien
Die drei Kaltblutmodelle stammen aus der CC0-Bibliothek von Mint.
Sie wurden skaliert und mit separat modelliertem Geschirr ausgestattet.
https://mint.gg/free-3d-models/draft-horse
https://mint.gg/free-3d-models/clydesdale-horse
https://mint.gg/free-3d-models/percheron-horse

Oberflächen, Baumgeometrie und Himmel von Poly Haven, CC0
https://polyhaven.com/license
Der Baum verwendet die Stamm- und Astgeometrie sowie die Blattverteilung
des Ausgangsmodells mit neu aufgebautem Blattwerk.

"""+'\n\n'.join(credits)+'\n\nDie HTML-Datei enthält die Lizenzhinweise für Three.js und meshoptimizer.\n'
(P/'Liesmich.txt').write_text(doc)
if __name__=='__main__':
 files=[P/('Eichbaum_1927_Edition.'+ext) for ext in ('blend','glb','html')]+sorted(P.glob('*.png'))+[P/'Liesmich.txt']
 assert len(files)==12,files
 assert all(f.stat().st_mtime>(P/'Eichbaum_1927_Edition.blend').stat().st_mtime for f in P.glob('*.png'))
 target=P/'Eichbaum_1927_Edition.zip'
 with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=3) as z:
  for f in files:z.write(f,arcname=f.name)
 with ZipFile(target) as z:print(z.namelist());assert z.testzip() is None
 print('ZIP',target.stat().st_size)
