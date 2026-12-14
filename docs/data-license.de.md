# Daten, Lizenz und Nutzungsbedingungen

[English](data-license.md) | Deutsch

Woher die Daten stammen und unter welchen Bedingungen du sie nutzen darfst.
Zurück zur [Dokumentationsübersicht](README.de.md).

- **Quelle der Preise:** Markttransparenzstelle für Kraftstoffe (MTS-K) beim
  Bundeskartellamt, bezogen über [Tankerkönig](https://www.tankerkoenig.de)
  unter der Lizenz CC BY 4.0. Die Quelle wird in den Attributen der Sensoren
  genannt und muss bei Veröffentlichungen angegeben werden.
- **Zweckbindung:** Die Daten dienen der Verbraucherinformation. Die Nutzung
  durch die Mineralölwirtschaft ist ausgeschlossen (§ 6 MTSKraftV). Die
  Integration ist für den privaten Gebrauch gedacht.
- **TankPuls:** Anonyme Nutzung mit Limits laut
  [TankPuls-Dokumentation](https://api.tankpuls.de/docs). Seit dem 14.
  Dezember 2026 beantwortet TankPuls anonyme Anfragen mit HTTP 403, und die
  Dokumentation ist nicht mehr öffentlich. Ein API-Key von TankPuls
  (admin@tankpuls.de) lässt sich in den Optionen eintragen; die Integration
  sendet ihn wie angegeben und umgeht die Sperre nicht.
- **Tankerkönig (optional, mit Key):** Die kostenlose API unter CC BY 4.0. Du
  brauchst einen persönlichen Key (siehe [API-Keys](api-keys.de.md)). Es
  gelten die Bedingungen der MTS-K: keine Nutzung durch die Mineralölwirtschaft
  oder deren IT-Dienstleister. Tankerkönig begrenzt die Suche auf 25 km und
  etwa eine Anfrage pro Minute und betreibt die freie API nach bestem
  Bemühen. Der Key wird nur an Tankerkönig gesendet.
- **Mehr-Tanken (Ersatz für TankPuls und Zusatzsorten in Deutschland):** Wird
  genutzt, solange TankPuls nicht antwortet (nur MTS-K-Tankstellen und
  MTS-K-Preise für E5, E10 und Diesel), und wenn du Super 98, Super 100,
  Premium-Diesel, HVO oder Autogas wählst. Es ist die inoffizielle Web-API von
  mehr-tanken.de ohne Key und kann sich ohne Ankündigung ändern oder
  wegfallen. Die Preise der Zusatzsorten sind keine MTS-K-Daten und werden 10
  Minuten zwischengespeichert; die Ersatzpreise werden bei jeder
  Aktualisierung frisch abgefragt. Nutze sie nur im eingestellten
  Aktualisierungsintervall.
- **InfraNode:** Laut
  [InfraNode](https://infranode.dev/daten/spritpreise-api/) gelten zusätzlich
  die Bedingungen der Datenquelle, unter anderem "Abruf nur bei tatsächlicher
  Nutzeraktion, kein automatisierter Dauerabruf im Hintergrund und keine
  dauerhafte Speicherung der Preise". Eine regelmäßige Aktualisierung in
  Home Assistant lässt sich damit streng genommen nicht vereinbaren. Nutze
  InfraNode daher mit einem langen Intervall oder bevorzuge TankPuls.
- **Andere Länder:** Die Preise stammen von den Diensten in
  [Länder und Datenquellen](countries.de.md). Frankreich nutzt die
  Licence Ouverte 2.0, Italien die IODL 2.0. Die Quelle wird in den Attributen
  der Sensoren und auf der Karte genannt. Für die übrigen Länder gelten die
  Bedingungen des jeweiligen Dienstes. Die Integration ruft die Daten nur im
  eingestellten Intervall ab. In Dänemark sind es die Preise, die die Ketten
  gesetzlich veröffentlichen müssen. Ist der spanische Ministeriumsdienst nicht
  erreichbar, nutzt Spanien Gasolina hoy (preciosgasolina.es, CC BY 4.0, mit den
  Daten des Ministeriums), das dann in der Quellenangabe genannt wird.
- **Ladestationen (optional):** Nur genutzt, wenn du sie einschaltest.
  OpenStreetMap-Daten stehen unter der ODbL, das Register der
  Bundesnetzagentur unter CC BY 4.0 (geliefert von InfraNode). Open Charge Map
  ist optional und hat je nach Datenanbieter gemischte Lizenzen, zum Beispiel
  CC BY-SA 4.0. Für dessen API-Key gelten die
  [Nutzungsbedingungen von Open Charge Map](https://openchargemap.org/site/about/terms)
  und die Fair-Use-Regel. NOBIL (Enova), ebenfalls optional, steht unter
  CC BY 4.0.
- **Dieses Projekt:** MIT-Lizenz, siehe [LICENSE](../LICENSE).

Die Integration ist ein inoffizielles Projekt und steht in keiner Verbindung
zu den genannten Diensten.
