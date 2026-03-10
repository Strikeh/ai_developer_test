# Nederlandstalige documentatie — RAG Documentation Assistant

## 1. Inleiding

In deze codebase hebben we een **Retrieval-Augmented Generation (RAG) assistant** gebouwd die vragen kan beantwoorden op basis van een verzameling interne documenten.

Het belangrijkste uitgangspunt van dit project is:

- de assistant mag **niet gokken**
- de assistant mag **geen externe kennis gebruiken alsof die uit de documentatie komt**
- de assistant moet **altijd proberen te antwoorden op basis van de documenten**
- als het antwoord niet in de documenten staat, moet dat **eerlijk gemeld worden**
- de assistant moet **bronvermeldingen tonen**

Dit project is dus geen gewone chatbot. Het is een **documentatie-assistent** die expliciet ontworpen is om betrouwbaar, uitlegbaar en controleerbaar te zijn.

---

## 2. Wat is RAG in eenvoudige woorden?

### Korte uitleg voor een leek

Stel dat je iemand hebt die vragen moet beantwoorden over een bedrijfsdossier.

Er zijn twee mogelijke manieren waarop die persoon kan antwoorden:

1. **Uit het hoofd**
2. **Door eerst de juiste documenten op te zoeken en dan pas te antwoorden**

Een klassieke chatbot werkt vaak te veel **uit het hoofd**. Dat is handig voor algemene kennis, maar gevaarlijk wanneer je correcte antwoorden nodig hebt over interne regels, processen of uitzonderingen.

Een **RAG-systeem** werkt anders:

1. het zoekt eerst in de documenten naar de meest relevante stukken tekst
2. het gebruikt daarna alleen die gevonden stukken om een antwoord op te stellen

Je kan het vergelijken met:

- eerst de juiste pagina’s in een handleiding opzoeken
- daarna pas het antwoord formuleren

Dat is precies wat we hier gebouwd hebben.

### Nog eenvoudiger

Je stelt een vraag.

Het systeem doet dan dit:

- **zoeken** in de documentatie
- **selecteren** van de beste tekststukken
- **beantwoorden** op basis van wat gevonden is
- **vermelden** uit welke bestanden het antwoord komt

Dus:

- geen wilde gok
- geen verborgen kennis
- geen verzonnen functionaliteit

---

## 3. Wat was het doel van deze implementatie?

De opdracht vroeg om een assistant te bouwen die vragen kan beantwoorden over een fictief construction software platform, op basis van interne documentatie.

Die documentatie was bewust niet perfect. Ze bevatte onder andere:

- officiële beschrijvingen
- historische documenten
- archived specs
- interne notities
- engineering notes
- slack dumps
- duplicaten
- gedeeltelijke contradicties

Dat maakt de opdracht realistischer.

In echte bedrijven is documentatie namelijk zelden perfect netjes. Er zijn vaak:

- oude documenten die nog rondzwerven
- interne discussies die geen officiële bron zijn
- kopieën van dezelfde informatie in andere bewoordingen
- documenten die verwijzen naar gedrag dat niet meer actueel is

Daarom was ons doel niet alleen:

- relevante tekst vinden

maar ook:

- **slim omgaan met bronkwaliteit**
- **officiële bronnen hoger wegen dan interne of verouderde documenten**
- **conflicten voorzichtig behandelen**
- **hallucinaties voorkomen**

---

## 4. Wat hebben we precies gebouwd?

We hebben een volledige, lokaal uitvoerbare RAG-pipeline gebouwd met de volgende onderdelen:

### Ingestion
Het systeem leest alle documenten in en zet ze om naar een uniforme interne representatie.

### Metadata inference
Het systeem probeert automatisch te bepalen wat voor soort document elk bestand is:

- officieel
- intern
- archived
- historical

### Text normalization
De inhoud wordt opgeschoond zonder betekenis te verliezen.

### Chunking
De documenten worden opgesplitst in bruikbare tekststukken.

### Embeddings
Elk tekststuk wordt omgezet naar een vectorrepresentatie voor semantisch zoeken.

### Vector store
De embeddings en tekststukken worden opgeslagen in ChromaDB.

### BM25 keyword search
Naast vector search hebben we ook klassieke keyword search toegevoegd.

### Hybrid retrieval
De resultaten van semantische zoekopdrachten en keyword search worden gecombineerd.

### Authority-aware ranking
Officiële en actuele documenten krijgen meer gewicht dan archived of interne notities.

### Reranking
De gevonden resultaten worden nog eens slimmer gesorteerd.

### Context building
Alleen de beste tekststukken worden samengebracht voor het taalmodel.

### Answer generation
Het taalmodel formuleert een antwoord uitsluitend op basis van die context.

### Anti-hallucination guards
Als er onvoldoende betrouwbare informatie is, weigert het systeem te speculeren.

### Citations
Het antwoord bevat de bronbestanden.

### CLI + API
Er is zowel een command line interface als een FastAPI endpoint.

### Evaluation + tests
We hebben tests en een evaluatieset toegevoegd om de kwaliteit te controleren.

---

## 5. Projectstructuur

De belangrijkste onderdelen staan in de volgende structuur:

- [rag_assistant/app](rag_assistant/app)
- [rag_assistant/scripts](rag_assistant/scripts)
- [rag_assistant/tests](rag_assistant/tests)
- [rag_assistant/eval](rag_assistant/eval)
- [rag_assistant/data](rag_assistant/data)

### Belangrijkste bestanden

- [rag_assistant/app/config.py](rag_assistant/app/config.py) — centrale configuratie
- [rag_assistant/app/schemas.py](rag_assistant/app/schemas.py) — Pydantic modellen
- [rag_assistant/app/prompts.py](rag_assistant/app/prompts.py) — prompt templates
- [rag_assistant/app/main.py](rag_assistant/app/main.py) — FastAPI app

### Ingestion

- [rag_assistant/app/ingestion/loader.py](rag_assistant/app/ingestion/loader.py)
- [rag_assistant/app/ingestion/metadata_inference.py](rag_assistant/app/ingestion/metadata_inference.py)
- [rag_assistant/app/ingestion/normalizer.py](rag_assistant/app/ingestion/normalizer.py)
- [rag_assistant/app/ingestion/chunker.py](rag_assistant/app/ingestion/chunker.py)
- [rag_assistant/app/ingestion/index_builder.py](rag_assistant/app/ingestion/index_builder.py)

### Retrieval

- [rag_assistant/app/retrieval/embedder.py](rag_assistant/app/retrieval/embedder.py)
- [rag_assistant/app/retrieval/vector_store.py](rag_assistant/app/retrieval/vector_store.py)
- [rag_assistant/app/retrieval/bm25_store.py](rag_assistant/app/retrieval/bm25_store.py)
- [rag_assistant/app/retrieval/hybrid_search.py](rag_assistant/app/retrieval/hybrid_search.py)
- [rag_assistant/app/retrieval/reranker.py](rag_assistant/app/retrieval/reranker.py)
- [rag_assistant/app/retrieval/retrieval_pipeline.py](rag_assistant/app/retrieval/retrieval_pipeline.py)

### Generation

- [rag_assistant/app/generation/context_builder.py](rag_assistant/app/generation/context_builder.py)
- [rag_assistant/app/generation/answer_generator.py](rag_assistant/app/generation/answer_generator.py)
- [rag_assistant/app/generation/guards.py](rag_assistant/app/generation/guards.py)

### Scripts

- [rag_assistant/scripts/ingest.py](rag_assistant/scripts/ingest.py)
- [rag_assistant/scripts/ask.py](rag_assistant/scripts/ask.py)
- [rag_assistant/scripts/evaluate.py](rag_assistant/scripts/evaluate.py)

---

## 6. Waarom deze architectuur?

We hebben gekozen voor een opdeling in duidelijke lagen omdat dat veel voordelen heeft:

### 6.1 Begrijpelijkheid
Elke laag heeft één duidelijke verantwoordelijkheid.

Voorbeeld:

- loader leest bestanden
- chunker splitst teksten
- embedder maakt embeddings
- retrieval zoekt relevante stukken
- answer generator formuleert een antwoord

Dat maakt de code veel eenvoudiger om te begrijpen.

### 6.2 Onderhoudbaarheid
Als je later iets wil vervangen, hoeft niet de hele pipeline herschreven te worden.

Voorbeelden:

- een ander embedding-model
- een andere vector database
- een andere reranker
- een andere LLM provider

### 6.3 Testbaarheid
Doordat elk deel apart is opgebouwd, kunnen we elk onderdeel afzonderlijk testen.

### 6.4 Uitbreidbaarheid
Deze architectuur laat later verbeteringen toe zoals:

- betere reranking
- metadata filtering
- streaming antwoorden
- alternatieve providers
- evaluatie dashboards

---

## 7. Waarom Python?

We hebben gekozen voor **Python 3.11+** omdat Python zeer geschikt is voor dit soort AI- en retrievaltaken.

### Voordelen van Python in deze context

- groot ecosysteem voor AI en data
- uitstekende ondersteuning voor vector search en embeddings
- snelle ontwikkelsnelheid
- duidelijke syntax
- veel bibliotheken beschikbaar
- ideaal voor technische oefeningen en prototypes

Voor een opdracht zoals deze is Python meestal de meest pragmatische keuze.

---

## 8. Waarom FastAPI?

We hebben **FastAPI** gebruikt voor de minimale API-laag.

### Waarom FastAPI een goede keuze is

- snel op te zetten
- modern en eenvoudig
- goede type hints
- mooie integratie met Pydantic
- automatische validatie van requests/responses
- eenvoudig lokaal te draaien

De opdracht vroeg geen complexe frontend, deployment of gebruikersbeheer. Daarom is een lichte API perfect passend.

---

## 9. Waarom ChromaDB?

We hebben gekozen voor **ChromaDB** als lokale vector store.

### Waarom ChromaDB?

- gemakkelijk lokaal te gebruiken
- weinig setup
- persistent opslagmodel
- goed voor kleine tot middelgrote projecten
- ideaal voor een technische test
- werkt goed met embeddings en metadata

De bedoeling was hier niet om een grote productiecluster op te zetten, maar om een duidelijke en werkbare oplossing te bouwen.

Daarom is ChromaDB een heel logische keuze.

---

## 10. Waarom BM25 naast embeddings?

Een van de belangrijkste ontwerpkeuzes was: **niet alleen vector search gebruiken**.

We hebben bewust ook **BM25 keyword search** toegevoegd.

### Waarom embeddings alleen niet genoeg zijn

Embeddings zijn sterk in:

- betekenis begrijpen
- semantische gelijkenis vinden
- relevante context vinden, zelfs bij andere formuleringen

Maar embeddings zijn soms minder goed in:

- exacte codes
- specifieke termen
- statusnamen
- rolbenamingen
- exacte bedrijfsjargon

Voorbeelden uit deze dataset:

- `INVOICING_COMPLETED`
- `Project Manager`
- `Administrator`
- `addendum`
- `block-level invoices`

Voor zulke termen is keyword search vaak sterker.

### Waarom hybrid retrieval beter is

Door vector search en BM25 te combineren krijgen we het beste van beide werelden:

- semantische relevantie
- exacte term matching

Dat maakt de retrieval betrouwbaarder.

---

## 11. Waarom metadata inference nodig was

De documenten stonden niet netjes opgesplitst in duidelijke categorieën zoals:

- officiële docs
- messy docs

In plaats daarvan kregen we één map met een mix van alles.

Daarom moest het systeem zelf infereren:

- wat een archived document is
- wat historisch is
- wat een interne note is
- wat vermoedelijk officieel is

### Hoe we dat doen

We kijken naar:

#### Bestandsnamen
Voorbeelden:

- `archived` → waarschijnlijk archived
- `historical` → waarschijnlijk historisch
- `notes` → waarschijnlijk intern
- `slack` → waarschijnlijk intern/slack
- `rules` → waarschijnlijk officieel
- `matrix` → waarschijnlijk officieel
- `workflow` → waarschijnlijk officieel

#### Inhoudelijke signalen
We verlagen de betrouwbaarheid als een document dingen zegt zoals:

- “Do not treat this document as official specification”
- “These messages may not represent final specifications”
- “ARCHIVED DOCUMENT”
- “Do not rely on this specification for current system behavior”

Dat is belangrijk omdat zo’n signalen aangeven dat een document niet als finale waarheid mag worden behandeld.

### Waarom dit belangrijk is

Zonder metadata inference zou het systeem mogelijk:

- archived specs even serieus nemen als current docs
- slack dumps op hetzelfde niveau plaatsen als rules
- foute of verouderde informatie bovenaan zetten

Dat zou de opdracht inhoudelijk breken.

---

## 12. Hoe bronkwaliteit wordt verwerkt

Een kernprobleem van deze opdracht is **bronkwaliteit**.

Niet elk document is even betrouwbaar.

Daarom hebben we een **authority score** toegevoegd.

### Voorbeeld van relatieve betrouwbaarheid

- officiële rules / matrix / workflow documenten → hoog
- duplicaten van officiële info → nog steeds hoog, maar iets lager
- interne notities → lager
- slack dumps → nog lager
- archived specs → het laagst

### Waarom dit nodig is

Als twee documenten elkaar tegenspreken, wil je niet dat een oud document het nieuwe gedrag overschrijft.

Dus:

- official/current wint van archived
- official/current wint van internal
- historical kan ondersteunend zijn, maar niet overheersend

### Praktisch effect

Bij een vraag zoals:

- “Can invoices exist on blocks?”

kan een oud document mogelijk verwijzen naar block-level invoices.

Maar onze ranking zorgt ervoor dat:

- current/official docs hoger eindigen
- archived/internal documents naar beneden geduwd worden
- het antwoord dus het huidige gedrag weerspiegelt

---

## 13. Waarom chunking nodig is

Je wil niet een volledig document als één groot blok embedden.

Waarom niet?

Omdat een vraag vaak maar over een klein onderdeel van een document gaat.

### Voorbeeld
Een document kan gaan over:

- project hiërarchie
- financiële regels
- edge cases
- special cases

Als je alles samenneemt in één embedding, wordt de representatie te vaag.

Daarom splitsen we documenten op in **chunks**.

### Onze aanpak
We doen eerst een **structure-aware split**:

- op headings
- op paragrafen
- op logische secties

Daarna:

- kleine stukken samenvoegen
- grote stukken met overlap opsplitsen

### Waarom overlap?

Omdat betekenis soms aan de grens van twee stukken zit.

Overlap zorgt ervoor dat belangrijke context niet verloren gaat.

---

## 14. Waarom reranking nodig is

De eerste retrieval-stap levert meestal een ruwe lijst van kandidaten op.

Daar zitten vaak:

- heel relevante chunks
- redelijk relevante chunks
- deels relevante maar lawaaierige chunks
- duplicaten

Daarom doen we nadien nog een **reranking**.

### Wat die doet
De reranker geeft extra gewicht aan:

- query-term overlap
- official/current bronnen
- betere bronkwaliteit

En geeft minder gewicht aan:

- archived docs
- internal notes
- bronnen met disclaimers

### Waarom dat nuttig is
Daardoor wordt de uiteindelijke context voor het taalmodel:

- compacter
- betrouwbaarder
- minder rommelig
- beter verdedigbaar

---

## 15. Waarom anti-hallucination guards nodig zijn

Een taalmodel heeft van nature de neiging om een antwoord te formuleren, ook wanneer de context te zwak is.

Dat wil je in deze opdracht absoluut vermijden.

Daarom hebben we **guards** ingebouwd.

### Guard 1 — Retrieval confidence
Als de retrieval te zwak is, antwoorden we niet inhoudelijk.

Dan geven we een refusal zoals:

> The provided documentation does not contain enough reliable information to answer this question.

### Guard 2 — Prompt constraints
We zeggen expliciet in de system prompt:

- gebruik alleen de context
- gebruik geen buitenkennis
- speculeer niet
- vermeld bronnen
- wees eerlijk over conflicten

### Guard 3 — Post-generation validation
We controleren of er bronnen aanwezig zijn en voegen waarschuwingen toe indien nodig.

### Waarom dit essentieel is
Zonder deze guards zou de assistant bijvoorbeeld dingen kunnen verzinnen zoals:

- Stripe-integratie
- SAP-export
- mobiele app ondersteuning

terwijl dat nergens in de documentatie staat.

---

## 16. Waarom bronvermeldingen verplicht zijn

Bronvermeldingen zijn belangrijk om drie redenen:

### 16.1 Controleerbaarheid
De gebruiker kan nagaan waar het antwoord vandaan komt.

### 16.2 Vertrouwen
Een antwoord met bronnen is geloofwaardiger dan een los antwoord zonder herkomst.

### 16.3 Debugbaarheid
Als het antwoord fout is, kan je makkelijker terugvinden waar het systeem de informatie haalde.

Dat is cruciaal in een demo én in echte bedrijfsomgevingen.

---

## 17. Hoe de query flow werkt

Wanneer een gebruiker een vraag stelt, gebeurt intern het volgende:

### Stap 1 — Vraag ontvangen
Bijvoorbeeld:

- “Can invoices exist on blocks?”

### Stap 2 — Query embedding
De vraag wordt omgezet naar een vector.

### Stap 3 — Semantic search
De vector store zoekt de semantisch meest vergelijkbare chunks.

### Stap 4 — BM25 search
Parallel zoekt BM25 naar chunks met relevante exacte termen.

### Stap 5 — Score fusion
Beide zoekresultaten worden gecombineerd.

### Stap 6 — Authority-aware ranking
Officiële/current bronnen krijgen meer gewicht.

### Stap 7 — Reranking
De topkandidaten worden nog eens herschikt op basis van kwaliteit en overlap.

### Stap 8 — Context building
De beste chunks worden geformatteerd voor de LLM.

### Stap 9 — Guard check
Als de retrieval te zwak is, stoppen we en geven we een refusal.

### Stap 10 — Answer generation
Het taalmodel maakt een antwoord op basis van de context.

### Stap 11 — Citations en notes
Bronnen en eventuele opmerkingen over conflicten worden toegevoegd.

---

## 18. Hoe de indexing flow werkt

Voor het bouwen van de index gebeurt dit:

### Stap 1 — Documenten laden
De bestanden worden gelezen uit de bronmap.

### Stap 2 — Normalisatie
De tekst wordt opgeschoond.

### Stap 3 — Metadata inference
Per document leiden we metadata af.

### Stap 4 — Chunking
Documenten worden opgesplitst in chunks.

### Stap 5 — Embeddings maken
Voor elke chunk genereren we embeddings.

### Stap 6 — Vector index vullen
Chunks + metadata + embeddings worden in Chroma opgeslagen.

### Stap 7 — BM25 index bouwen
Op dezelfde chunks bouwen we ook een BM25 index.

Hierdoor kan het systeem later snelle en betrouwbare retrieval doen.

---

## 19. Waarom we ook een lokale fallback hebben toegevoegd

Tijdens de implementatie bleek dat configuratie en API-toegang soms kunnen falen.

Daarom hebben we het systeem robuuster gemaakt met fallbacks.

### Embedding fallback
Als externe embeddings niet beschikbaar zijn, kan het systeem terugvallen op een lokale embeddingstrategie.

### Answer fallback
Als chat generation niet beschikbaar is, kan het systeem terugvallen op een eenvoudigere extractive aanpak.

### Waarom dit nuttig is
Dit maakt de applicatie:

- robuuster
- beter testbaar
- minder fragiel
- bruikbaar in meer omgevingen

Voor een technische oefening is dat een sterk pluspunt, omdat het toont dat we rekening houden met foutscenario’s.

---

## 20. Hoe je dit aan een niet-technische stakeholder uitlegt

Hier is een mogelijke uitleg voor iemand zonder technische achtergrond:

> We hebben een slimme zoek- en antwoordmachine gebouwd voor interne documentatie.
> 
> In plaats van zomaar een antwoord te verzinnen, zoekt het systeem eerst in de bedrijfsdocumenten naar de meest relevante stukken tekst.
> Daarna gebruikt het alleen die gevonden informatie om een antwoord te formuleren.
> 
> Het systeem houdt ook rekening met de kwaliteit van documenten. Een officiële regel of workflow weegt zwaarder dan een oude notitie of een Slack-gesprek.
> Daardoor zijn de antwoorden betrouwbaarder.
> 
> Als de documentatie geen antwoord bevat, zegt het systeem dat eerlijk, in plaats van iets te verzinnen.
> En bij elk antwoord toont het ook uit welke documenten de informatie komt.

Dat vat de businesswaarde goed samen.

---

## 21. Welke problemen lost deze oplossing op?

### Probleem 1 — Verspreide kennis
Informatie zit verspreid over veel bestanden.

**Oplossing:** één centrale vraaginterface.

### Probleem 2 — Verouderde documenten
Niet alle bronnen zijn even actueel.

**Oplossing:** authority-aware ranking en penalties.

### Probleem 3 — Exacte termen worden soms gemist
Semantische search alleen is niet genoeg.

**Oplossing:** hybrid retrieval met BM25.

### Probleem 4 — Hallucinaties
Een klassiek LLM kan dingen verzinnen.

**Oplossing:** prompt constraints + guards + citations.

### Probleem 5 — Moeilijk verifieerbare antwoorden
Zonder bronvermelding weet je niet waar een antwoord vandaan komt.

**Oplossing:** verplichte citations.

---

## 22. Wat zijn de sterkste punten van deze oplossing?

### Sterk punt 1 — Grounded answers
Antwoorden zijn gebaseerd op opgehaalde context.

### Sterk punt 2 — Hybrid retrieval
Combinatie van semantisch zoeken en keyword search.

### Sterk punt 3 — Bronkwaliteit wordt meegewogen
Niet elk document wordt als even betrouwbaar behandeld.

### Sterk punt 4 — Expliciete refusal behavior
Het systeem speculeert niet wanneer de informatie ontbreekt.

### Sterk punt 5 — Goede uitlegbaarheid
De architectuur is helder, modulair en verdedigbaar.

### Sterk punt 6 — Testbaarheid
We hebben unit tests en een evaluatieset toegevoegd.

---

## 23. Welke beperkingen zijn er nog?

Geen enkele eerste versie is perfect. Ook deze oplossing heeft beperkingen.

### Beperking 1 — Heuristische metadata inference
We leiden bronkwaliteit af op basis van patronen en signalen. Dat is sterk, maar niet perfect.

### Beperking 2 — Heuristische reranking
Een cross-encoder reranker zou nog betere ranking kunnen geven.

### Beperking 3 — Kleine dataset
De dataset is relatief klein, waardoor sommige geavanceerde optimalisaties minder nodig zijn, maar ook minder zichtbaar renderen.

### Beperking 4 — Antwoordkwaliteit blijft afhankelijk van retrieval
Zelfs een goed taalmodel kan geen correct antwoord geven als retrieval de verkeerde context teruggeeft.

### Beperking 5 — Beperkte conflictresolutie
We wegen conflicten slim af, maar een nog rijkere conflictanalyse zou mogelijk zijn.

---

## 24. Welke verbeteringen zouden we met meer tijd toevoegen?

### 24.1 Cross-encoder reranking
Een krachtigere reranker zou retrievalkwaliteit verder verbeteren.

### 24.2 Metadata filtering
Bijvoorbeeld expliciet filteren op documenttype of bronkwaliteit.

### 24.3 Betere chunking op tokenniveau
Nu is de chunking pragmatisch en effectief, maar tokengebaseerde chunking zou nog preciezer zijn.

### 24.4 Meer evaluatie
Een grotere eval set met meetbare metrics zou nuttig zijn.

### 24.5 UI laag
Een kleine webinterface zou de demo gebruiksvriendelijker maken.

### 24.6 Meer granulariteit in citations
Bijvoorbeeld bestand + sectie + chunk-id.

### 24.7 Actieve conflictmelding
Het antwoord zou nog explicieter kunnen aangeven wanneer oude en nieuwe bronnen botsen.

---

## 25. Waarom dit een sterke technische oefening is

Deze implementatie toont niet alleen dat we een RAG kunnen bouwen, maar ook dat we nadenken over:

- betrouwbaarheid
- bronkwaliteit
- architectuur
- testbaarheid
- foutafhandeling
- pragmatische keuzes
- uitlegbaarheid

Dat is belangrijk, omdat een goede oplossing niet alleen technisch moet werken, maar ook inhoudelijk verdedigbaar moet zijn.

---

## 26. Samenvatting in één alinea

We hebben een modulaire RAG-assistant gebouwd die interne documentatie inleest, opsplitst in tekststukken, indexeert via embeddings en BM25, relevante context terugvindt via hybrid retrieval, officiële documenten hoger laat wegen dan archived of interne notities, vervolgens een grounded antwoord laat genereren met bronvermeldingen, en eerlijk weigert te antwoorden wanneer de documentatie onvoldoende informatie bevat.

---

## 27. Samenvatting in heel eenvoudige taal

Als je het in één zin aan een niet-technische persoon uitlegt:

> We hebben een slimme documentzoeker gebouwd die eerst in de juiste bedrijfsdocumenten zoekt en pas daarna een antwoord formuleert, zodat de antwoorden betrouwbaarder zijn en controleerbaar blijven.

---

## 28. Praktische bestanden om te bekijken

Als je de implementatie wil begrijpen, begin dan best met deze bestanden:

1. [rag_assistant/app/config.py](rag_assistant/app/config.py)
2. [rag_assistant/app/ingestion/metadata_inference.py](rag_assistant/app/ingestion/metadata_inference.py)
3. [rag_assistant/app/ingestion/chunker.py](rag_assistant/app/ingestion/chunker.py)
4. [rag_assistant/app/retrieval/hybrid_search.py](rag_assistant/app/retrieval/hybrid_search.py)
5. [rag_assistant/app/retrieval/retrieval_pipeline.py](rag_assistant/app/retrieval/retrieval_pipeline.py)
6. [rag_assistant/app/generation/guards.py](rag_assistant/app/generation/guards.py)
7. [rag_assistant/app/generation/answer_generator.py](rag_assistant/app/generation/answer_generator.py)
8. [rag_assistant/scripts/ingest.py](rag_assistant/scripts/ingest.py)
9. [rag_assistant/scripts/ask.py](rag_assistant/scripts/ask.py)
10. [rag_assistant/README.md](rag_assistant/README.md)

---

## 29. Conclusie

De gekozen oplossing is bewust pragmatisch, maar tegelijk inhoudelijk sterk.

We hebben niet zomaar “een chatbot” gebouwd, maar een systeem dat:

- documentgedreven werkt
- bronkwaliteit begrijpt
- conflicten voorzichtig behandelt
- niet mag hallucineren
- uitlegbaar en controleerbaar is

Dat maakt deze oplossing geschikt als technische oefening én als sterke basis voor verdere uitbreiding.
