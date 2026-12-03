# Project Brief

## Ziel

Home-Assistant-Custom-Integration **TankeBilliger** (Domain
`tankebilliger`) für Spritpreise in Deutschland. Nutzer wählen die
Datenquelle und beliebig viele Kraftstoffarten (E5, E10, Diesel).

## Anforderungen

- Zwei Datenquellen: TankPuls (Standort und Radius) und InfraNode (Stadt).
- Mehrere Kraftstoffarten gleichzeitig (mehrere Fahrzeuge).
- Einzelne Tankstellen beobachten (eigenes Gerät, Preise, Geöffnet).
- Gute Anwenderdokumentation und erklärte Konfiguration (README, DE).
- Fortschritt und Stand in dieser Memory Bank pflegen.

## Rahmenbedingungen

- Nur Deutschland (Daten stammen aus MTS-K via Tankerkönig, CC BY 4.0).
- Kein API-Key, Standard-Python/aiohttp, HA 2025.1 oder neuer.
- Projektordner: `OneDrive\Develop\HomeAssisstant\TankPlus` (Ordnername ist
  historisch, die Integration heißt TankeBilliger).
