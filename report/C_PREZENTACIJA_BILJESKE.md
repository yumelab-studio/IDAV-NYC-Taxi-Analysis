# Dio C — bilješke za prezentaciju i odbranu

## Šta obuhvata moj dio

Geografske zone, pickup/drop-off mape, najprometnije veze između zona i interaktivni dashboard. Istraživačko pitanje RQ2 glasi: koje zone imaju najviše početaka i završetaka vožnji i koji su glavni tokovi između njih?

## Podaci i metoda — oko 30 sekundi

„Koristimo isti očišćeni skup v1.0 za maj i juni 2025. kao dijelovi A i B. U njemu je 8.781.950 vožnji. Nakon provjere stvarnog vremena polaska ostaje 8,781,929 vožnji; 21 zapis pada izvan odabranog perioda. Primjenjujemo zajedničku oznaku eligible_spatial. ID-jeve povezujemo sa službenim TLC zonama i granicama. Sve mape i filteri koriste vrijeme početka vožnje u New Yorku.”

## Glavni rezultati — oko 60 sekundi

- Najviše pickupova: **JFK Airport — 379,165**.
- Najviše drop-offova: **Upper East Side South — 344,853**.
- Najčešća veza između različitih zona: **Upper East Side South → Upper East Side North — 52,832** vožnje.
- Oba kraja su na mapi za **8,715,904** vožnji. Najmanje jedan kraj nije moguće prikazati za **66,025** vožnji.
- Pokrivenost pickup mape: **99.79%**; drop-off mape: **99.34%**. Nazivnik za ove procente je cijeli prostorni skup od 8,781,929 vožnji.
- Unutar iste zone počinje i završava **387,597** vožnji. One su uključene u tabelu tokova između borough područja, a isključene iz rangiranja različitih zona.

Brojevi su iz izvršene analize. Zarezi u zapisima iznad označavaju hiljade; decimalni separator u izvornim tabelama je tačka.

## Demonstracija cijelog dashboarda — oko 90 sekundi

1. Kliknuti **Reset view**. Glavni izbori su **Show**, **Area**, **Time of day** i **Dates & weekdays**.
2. Preko **Zones & maps** pokazati pickup/drop-off mapu, broj mapiranih vožnji, aktivne zone i rang deset najprometnijih zona.
3. Preko **Routes & flows** pokazati vidljivu mapu deset najčešćih veza, rangiranje usmjerenih ruta i heatmapu borough tokova. Zelena označava početak, a narandžasta kraj; linije nisu stvarne putanje ulicama.
4. Za Queens → Manhattan odabrati **Pickups**, **Area: Queens**, a u rutama **Destination area: Manhattan**. U Drop-offs prikazu Area bira odredište, dok se drugi kraj bira kroz **Origin area**. Potvrda izbora piše u retku From → To.
5. Preko **↑ Filters** izabrati **Morning**, zatim se vratiti na Routes & flows i pokazati kako se mijenjaju vodeće veze. Sve vremenske opcije koriste vrijeme početka vožnje u New Yorku.
6. Za ukupnu borough matricu iz izvještaja resetovati filtere i uključiti **Include trips within one zone**. Ta opcija zajedno mijenja mapu ruta, rangiranje i heatmapu.
7. Preko **Data & downloads** pokazati obje pokrivenosti, kompletne tabele i CSV preuzimanje, korake pripreme skupa i metodološka ograničenja. Svi prikazi su dostupni bez dodatnog prekidača za mape.

## Pitanja koja mogu doći na odbrani

**Jesu li linije na mapi stvarne putanje taksija?** Ne. To su direktne veze između centara zona polaska i dolaska; podaci ne sadrže GPS putanju.

**Zašto neke lokacije nisu na mapi?** Oznake Unknown i Outside of NYC postoje u službenoj lookup tabeli, ali nemaju odgovarajući poligon. Ne dodjeljujemo ih proizvoljno drugoj zoni, nego ih prikazujemo u brojačima pokrivenosti.

**Da li drop-off mapa za 08 sati prikazuje sva iskrcavanja u 08 sati?** Prikazuje odredišta vožnji koje su počele u 08:00–08:59, da bi obje endpoint mape koristile isti skup vožnji.

**Znači li tamnija zona veću gustoću ili neispunjenu potražnju?** Prikazuje više zabilježenih vožnji po zoni. Zone nisu jednake površine; broj nije normalizovan po površini ili broju stanovnika. Ne mjerimo zahtjeve koji nisu ostvareni.

**Zašto postoje dva nazivnika kod ruta?** Rangiranje između različitih zona isključuje vožnje unutar jedne zone. Matrica prati opciju Include trips within one zone; za rezultate matrice iz izvještaja ta opcija treba biti uključena. Obje analize ruta zahtijevaju da su oba kraja mapirana.

**Zašto nije korišten demo iz 2024?** Konačni rezultati moraju biti usklađeni s dijelovima A i B za maj–juni 2025. Demo je dostupan samo uz `--demo` i odvojeno je označen.

## Predaja i doprinos

- Izvršeni notebook: `geography/geographic_analysis.ipynb`.
- Izvještaj za spajanje s A/B: `report/IDAV_geographic_analysis_report.md`.
- Četiri slike i interaktivne verzije: `report/figures/09_rq2_figure_*`.
- Tabele i provjereni ulazni izvori: `report/tables/09_*`.
- Kod i dashboard: `geography/zone_analysis.py`, `project_analysis.py`, `static_figures.py`, `dashboard.py`.

Opis doprinosa: prostorna analiza i provjera pokrivenosti zona, mape pickup/drop-off lokacija, analiza usmjerenih tokova i borough područja, interaktivni dashboard, reproduktivan notebook i pripadajući dio izvještaja. Prije predaje treba razumjeti ove korake i moći ih pokazati na odbrani.
