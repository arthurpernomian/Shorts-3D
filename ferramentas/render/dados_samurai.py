# Monta dados_samurai.js (window.DADOS) a partir das medidas frame a frame do original.
import json, os
R = os.path.join(os.path.dirname(__file__), '..', '..', '_trab', 'dados')
fr = json.load(open(os.path.join(R, 'samurai_frames.json')))['frames']
M = [{k: x.get(k) for k in ('dx', 'dy', 'esc', 'rot', 'spd')} for x in fr[:469]]
T = json.load(open(os.path.join(R, 'samurai_trilhas.json')))
LEG = [(0,4,'He'),(5,13,'rolled'),(14,16,'the'),(17,26,'bomb'),(27,31,'into'),(32,35,'the'),(36,44,'enemy'),(45,58,'camp'),
 (59,64,'but'),(65,71,'made'),(72,80,'sure'),(81,93,"it wouldn't"),(94,110,'go off.'),(111,116,'You'),(117,125,'see,'),
 (126,153,'10,000'),(154,170,'Samurai'),(171,174,'are'),(175,184,'camped'),(185,196,'outside'),(197,211,'his city'),
 (212,215,'and'),(216,232,'they attack'),(233,255,'at sunrise.'),(256,267,'So'),(268,280,'he shows'),(281,285,'his'),
 (286,297,'captain'),(298,309,'the bomb'),(310,322,'he built.'),(323,329,'But the'),(330,344,'captain'),(345,356,'tosses'),
 (357,359,'it'),(360,368,'right'),(369,381,'back.'),(382,397,'A bomb'),(398,401,'that'),(402,410,"doesn't"),(411,416,'even'),
 (417,439,'explode?'),(440,449,'Get out'),(450,468,'of my tent.')]
FALA = [(386,388),(393,400),(402,405),(406,413),(414,418),(420,439),(444,448),(449,451),(452,453),(454,459),(461,469)]
open(os.path.join(os.path.dirname(__file__), 'dados_samurai.js'), 'w').write(
  'window.DADOS=' + json.dumps({'M': M, 'T': T, 'LEG': LEG, 'FALA': FALA}) + ';')
