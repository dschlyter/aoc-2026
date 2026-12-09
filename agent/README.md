# Mitt agentsystem

Fyll i instruktionerna så att någon annan kan köra och vidareutveckla agenten från en ny klon.

**Målet är ett automatiserat flöde med så lite mänsklig inblandning som möjligt.** Du bygger och konfigurerar systemet; efter start driver systemet arbetet mellan stegen. Du får använda AI för att bygga systemet. Att manuellt chatta fram dagens lösning är AI-assisterad problemlösning och uppfyller inte i sig agentspårets mål.

Börja smått och bygg vidare. Beskriv vilka steg som är automatiserade, när du behövde hjälpa till och vad du vill automatisera härnäst.

## Installera och konfigurera

- Ange verktyg, versioner, modeller och nödvändiga lokala beroenden.
- Beskriv miljövariabler med tomma eller ofarliga exempelvärden. Dela aldrig nycklar eller sessioner.
- Ange hur år, dag och del väljs. Året ska matcha `advent.json`; 2025 är vår övningsår.

## Kör och testa

Lägg in dina faktiska kommandon för installation, en agentkörning och tester. Beskriv hur man provar flödet med egna små testdata och utan att skicka svar till AoC. Förklara vilka steg som kräver mänsklig hjälp.

## Förstå och ändra flödet

- Beskriv hämta → skriva kod → testa → rätta fel och testa igen → lämna svar → publicera och var respektive steg finns i koden.
- Visa hur systemet använder återkoppling, begränsar omförsök, respekterar väntetider och stannar när det behöver hjälp.
- Lägg agentinstruktioner i `instructions/` och länka till dem här.
- Visa hur man ändrar en instruktion, byter modell och återupptar en avbruten körning.
- Beskriv ett förbättringsförslag och vad du har lärt dig av tidigare försök.

## Agentpushar från GitHub Actions

När du pushar från din dator startar **Publicera Advent-lösningar** automatiskt.
Om agenten körs i GitHub Actions och pushar med jobbets `GITHUB_TOKEN` startar
GitHub däremot inte ett nytt push-workflow. Det förhindrar oändliga kedjor av körningar.

Låt därför **agentens eget workflow** starta `advent.yml` uttryckligen efter en lyckad
push till repots default branch. Det är samma publiceringsflöde som när du pushar själv.

Ge agentjobbet dessa rättigheter (behåll andra rättigheter som just din agent behöver):

```yaml
permissions:
  contents: write
  actions: write
```

Lägg detta steg **efter steget som committar och pushar lösningen**:

```yaml
- name: Starta kodanalysen efter push
  env:
    GH_TOKEN: ${{ github.token }}
    GH_REPO: ${{ github.repository }}
    DEFAULT_BRANCH: ${{ github.event.repository.default_branch }}
  run: gh workflow run advent.yml --ref "$DEFAULT_BRANCH"
```

Exemplet använder GitHub CLI (`gh`), som finns på GitHubs `ubuntu-latest`-runner.
Ingen extra personlig GitHub-nyckel behövs för detta steg. Behåll
`.github/workflows/advent.yml`, dess `workflow_dispatch` och `id-token: write`.
Kör inte `publish.py` direkt från agentens eget workflow: vårt API förväntar sig
identiteten från `advent.yml`, som också får rätt commit när det startas på default branch.

Om koden redan är pushad men analysen inte startade kan du välja
**Actions → Publicera Advent-lösningar → Run workflow** och repots default branch.
AoC-godkännandet krävs fortfarande innan kodanalysen kan bli färdig.

[GitHubs beskrivning av GITHUB_TOKEN och workflow-triggers](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow).

## Data och rapporter

Spara dagens lösning i `days/01/agent/`. Cachelagra AoC-material i `.private/`, respektera väntetider och stoppa återkommande fel. Kör inte loopar som gissar svar.

Rapportera använda modeller i dagens `days/NN/agent/run.json`, utan uppgiftstext, indata eller konversationer. Formatet beskrivs i `runs/README.md`. GitHub-workflowet kopplar rapporten till samma commit som lösningen.
