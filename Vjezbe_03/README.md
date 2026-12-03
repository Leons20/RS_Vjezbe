# Konkurentna obrada zahtjeva prema lokalnom "Kamere" poslužitelju

### HTTP rute:

#### POST /auth/register

#### POST /auth/login

#### GET /kamere

#### GET /kamere/{kamera_id}/ocitanje

#### GET /health

### curl naredbe:

#### Autentifikacija – POST /auth/login

TOKEN=$(curl -s -X POST \
 "https://fipubot.unipu.hr/rs3/auth/login" \
 -H "Content-Type: application/json" \
 -H "Accept: application/json" \
 -d '{
"unipu_email": "lstanic@unipu.hr",
"lozinka": "LOZINKA"
}' | jq -r '.access_token')

#### Autorizacija – GET /kamere

curl -X GET \
 "https://fipubot.unipu.hr/rs3/kamere" \
 -H "Authorization: Bearer $TOKEN" \
 -H "Accept: application/json"

|              Način dohvata               | Izmjereno trajanje (s) | Uspješna očitanja |
| :--------------------------------------: | :--------------------: | :---------------: |
|              Sekvencijalno               |         1.8908         |         6         |
| Konkurentno, najviše 2 aktivna zahtjeva  |         0.9716         |         6         |
| Konkurentno, najviše 6 aktivnih zahtjeva |         0.3635         |         6         |

Sekvencijalna obrada traje dulje jer svaki zahtjev čeka završetak prethodnog, dok konkurentna obrada omogućuje istodobno slanje više zahtjeva, čime se smanjuje ukupno vrijeme čekanja, a povećanjem ograničenja sa 2 na 6 aktivnih zahtjeva dodatno se ubrzava dohvat svih očitanja.

### Zadatak 2 - rezultati

U zadatku je implementirano testiranje različitih scenarija očitanja kamera pomoću biblioteke `aiohttp`.

Testiranjem kamere PU-02 potvrđeno je da u scenariju `normalno` poslužitelj vraća HTTP 200, dok u scenariju `poteskoce` prvi pokušaj vraća HTTP 503, a drugi pokušaj HTTP 200. Implementirani automatski retry uspješno je prepoznao privremenu pogrešku i ponovio zahtjev.

Kod kamere RO-02 testiran je timeout od jedne sekunde. Sva tri pokušaja završila su istekom vremena čekanja, što je očekivano jer poslužitelj za odgovor treba približno tri sekunde. Između pokušaja primijenjen je eksponencijalni backoff od 0,5 i 1 sekunde.

U prvom testu s 160 konkurentnih zahtjeva 120 zahtjeva je uspješno završilo s HTTP statusom 200, a 40 zahtjeva s HTTP statusom 429. Ukupno trajanje testa iznosilo je 1,083 sekundi.

U drugom testu, u kojem je implementirano automatsko ponavljanje zahtjeva nakon HTTP 429, ukupno 41 zahtjev prvotno je odbijen. Nakon čekanja prema vrijednosti zaglavlja `Retry-After` koja je iznosila 30 sekundi i ponovnog slanja, svih 41 zahtjeva naknadno je uspješno završilo. Konačno je ostvareno 160 uspješnih očitanja, a ukupno trajanje testa iznosilo je 30,682 sekundi.

Rezultati potvrđuju da retry mehanizam, timeout i eksponencijalni backoff omogućuju pouzdanije dohvaćanje podataka u uvjetima privremenih pogrešaka i ograničenja broja zahtjeva.
