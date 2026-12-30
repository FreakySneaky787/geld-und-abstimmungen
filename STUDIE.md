# Kauft Geld Abstimmungen?

**Was 114 eidgenössische Vorlagen über Werbung, Geld und Resultate zeigen**

Studie für politswiss.ch, Stand 30. Dezember 2026. Nicht fachlich begutachtet. Fragen und Regeln wurden [vor dem Öffnen des Datensatzes festgelegt](ANALYSEPLAN.md), spätere Änderungen stehen dort mit Grund. Die persönliche Meinung des Autors steht getrennt davon in einem eigenen Kasten am Ende.

## Das Wichtigste in Kürze

- **Auf den ersten Blick gibt es einen Zusammenhang.** Je 10 Prozentpunkte mehr Ja-Inserate lag der Ja-Anteil an der Urne im Schnitt 2,0 Prozentpunkte höher.
- **Auf den zweiten Blick ist er nicht nachweisbar.** Sobald man berücksichtigt, wie stark die Parteien hinter einer Vorlage sind und ob es eine Volksinitiative ist, bleibt kein klarer Zusammenhang (−0,6 Punkte, Unsicherheitsbereich −1,6 bis +0,4).
- **Parteien und Bundesrat sind die besseren Vorboten.** Die Seite mit mehr Inseraten gewann in 66 % der Fälle, die Seite des Bundesrats und das grössere Parteienlager in je 79 %.
- **Die Seite mit mehr Geld gewann nur in der Hälfte der Fälle:** bei 10 von 20 Vorlagen von März 2024 bis März 2026, gemessen an den deklarierten Einnahmen.
- **Das beweist nicht, dass Geld wirkungslos ist.** Kleine Wirkungen kann diese Studie nicht ausschliessen, und bei knappen Abstimmungen können kleine Wirkungen entscheiden.

## Womit gerechnet wurde

Alle Zahlen stammen aus dem [Swissvotes-Datensatz](https://swissvotes.ch/page/dataset) (Stand 30.11.2026, CC BY 4.0). Er enthält zu jeder Vorlage unter anderem das Resultat, die Parteiparolen und seit 2013 die Zahl der Zeitungsinserate für Ja und Nein aus [rund 50 Printmedien](https://swissvotes.ch/page/dataset/codebook-de.pdf). Seit 2024 kommen die deklarierten Einnahmen der Kampagnen dazu.

Ausgewertet wurden 114 Vorlagen von 43 Abstimmungstagen zwischen März 2013 und Juni 2026: 55 Volksinitiativen und 59 Vorlagen der Behörden. Nicht dabei sind 14 Vorlagen, zu denen Inserate fehlen oder zu denen es weniger als 10 klare Ja- oder Nein-Inserate gab ([Liste mit Gründen](ergebnisse/ausgeschlossen.csv)). Stichfragen zählen nicht.

## Ergebnisse

### 1. Werbung ist oft einseitig

Bei 64 von 114 Vorlagen stammten mindestens drei Viertel der Inserate von derselben Seite. Volksinitiativen hatten es schwerer: In der Mitte der Rangliste (Median) warben nur 24 % der Inserate für ein Ja, bei Vorlagen der Behörden 71 %.

Einseitige Werbung reichte aber oft nicht. Bei 57 Vorlagen gab es mehr Ja- als Nein-Inserate, 22 davon lehnte das Volk trotzdem ab. Umgekehrt sagte das Volk bei 16 von 55 Vorlagen Ja, obwohl mehr für ein Nein geworben wurde.

![Streudiagramm: Anteil der Ja-Inserate und Ja-Anteil an der Urne](grafiken/1_inserate_und_ja_anteil.png)

### 2. Parteien und Bundesrat liegen öfter richtig

| Wer gewinnt an der Urne? | Treffer | Quote | Unsicherheitsbereich (95 %) |
|---|---|---|---|
| Seite mit mehr Inseraten | 74 von 112 | 66 % | 57 bis 74 % |
| Seite mit dem grösseren Parteienlager | 88 von 112 | 79 % | 70 bis 85 % |
| Seite des Bundesrats | 89 von 112 | 79 % | 71 bis 86 % |

Zwei Vorlagen mit gleich vielen Ja- und Nein-Inseraten sind nicht mitgezählt. «Gewinnen» meint das Volksmehr. Zwei Vorlagen scheiterten trotz Volksmehr am Ständemehr: der [Familienartikel 2013](https://politswiss.ch/abstimmungen/?nr=567) und die [Konzernverantwortungsinitiative 2020](https://politswiss.ch/abstimmungen/?nr=636).

Am aussagekräftigsten sind die 25 Fälle, in denen die Mehrheit der Inserate gegen den Bundesrat warb: **20-mal gewann der Bundesrat, 5-mal die Seite mit mehr Inseraten** ([Liste](ergebnisse/F2_streitfaelle.csv)).

![Trefferquoten der drei Regeln](grafiken/2_trefferquoten.png)

### 3. Der Zusammenhang verschwindet, wenn man Parteistärke und Rechtsform berücksichtigt

Vorlagen mit starker Unterstützung der Parteien haben meist auch mehr Ja-Inserate. Man muss die beiden Dinge deshalb trennen. Das macht eine Regression, die alle Merkmale gleichzeitig einrechnet:

| Merkmal | Verbundene Veränderung des Ja-Anteils | Unsicherheitsbereich (95 %) |
|---|---|---|
| 10 Punkte mehr Ja-Inserate | −0,6 Punkte | −1,6 bis +0,4 |
| 10 Punkte mehr Wählendenanteil im Ja-Lager | +5,1 Punkte | +3,0 bis +7,2 |
| Volksinitiative statt Behördenvorlage | −5,7 Punkte | −14,6 bis +3,3 |

Der Unsicherheitsbereich bei den Inseraten enthält die Null. Es ist also **kein klarer Zusammenhang nachweisbar**. Dasselbe zeigt der Vorhersagetest: Wer das Resultat nur aus Parteistärke und Rechtsform schätzt, liegt im Schnitt 8,2 Punkte daneben. Mit den Inseraten dazu sind es ebenfalls 8,2 Punkte.

Neun Gegenproben mit anderer Auswahl ergeben ein ähnliches Bild. Nur bei den 24 knappen Vorlagen (45 bis 55 % Ja) liegt der Bereich ganz unter null, also mehr Ja-Werbung bei etwas weniger Ja-Stimmen. Das sollte man nicht überbewerten: Diese Gruppe ist klein und nach dem Resultat ausgewählt, und bei neun Proben kann eine auch zufällig ausschlagen.

![Schätzwerte aller Modelle](grafiken/3_zusammenhang.png)

### 4. Je knapper, desto mehr Werbung

Vorlagen mit mehr Inseraten gingen tendenziell knapper aus (Rangkorrelation −0,22, Bereich −0,38 bis −0,04). Der Zusammenhang ist schwach. Er passt dazu, dass Kampagnen vor allem dort investieren, wo es knapp werden könnte. Er könnte aber auch bedeuten, dass Werbung Abstimmungen knapper macht. Diese Daten können das nicht unterscheiden.

### 5. Beim Geld selbst: 10 von 20

Für 20 Vorlagen zwischen März 2024 und März 2026 enthält der Datensatz deklarierte Einnahmen, zusammen 72,5 Millionen Franken. Die Seite mit mehr Geld gewann 10-mal, die Seite des Bundesrats 15-mal. Mit 20 Fällen ist das nur eine Momentaufnahme: Der Unsicherheitsbereich beim Geld reicht von 30 bis 70 %. Dieser Vergleich war im ursprünglichen Plan nicht vorgesehen, er kam nachträglich dazu.

Es fehlen die Vorlagen ab Juni 2026, weil der Datensatz dazu noch keine Beträge enthält. Darunter ist die Kampagne mit dem bis August 2026 höchsten gemeldeten Budget: die Initiative [«Keine 10-Millionen-Schweiz»](https://politswiss.ch/abstimmungen/nachhaltigkeitsinitiative-2026/) mit [16,27 Millionen Franken](https://www.srf.ch/news/schweiz/urnengang-vom-27-september-fast-acht-millionen-franken-fuer-den-abstimmungskampf-budgetiert). Dort hatte die Nein-Seite mehr Geld und gewann.

![Deklarierte Einnahmen und Resultat bei 20 Vorlagen](grafiken/4_geld_seit_2024.png)

Inserate und Geld zeigen meist in dieselbe Richtung (Rangkorrelation 0,73, Bereich 0,28 bis 0,92, 16 Vorlagen). Es gibt Ausnahmen: Bei der [SRG-Initiative](https://politswiss.ch/abstimmungen/srg-initiative-2026/) warben 52 % der Inserate für ein Ja, das Ja-Lager hatte aber nur 24 % des Geldes.

## Grenzen

- **Korrelation ist nicht Ursache.** Wer eine Niederlage fürchtet, wirbt vielleicht mehr. Dann sieht Werbung wirkungslos aus, obwohl sie Schlimmeres verhindert hat.
- **Kleine Wirkungen bleiben möglich.** Der Unsicherheitsbereich reicht bis +0,4 Punkte je 10 Punkte Ja-Inserate. Eine Verschiebung von 25 auf 75 % Ja-Inserate könnte also mit bis zu 2,2 Punkten verbunden sein. Die [Masseneinwanderungsinitiative](https://politswiss.ch/abstimmungen/?nr=580) wurde 2014 mit [50,33 % Ja](https://swissvotes.ch/vote/580.00) angenommen.
- **Vielleicht wird zu viel herausgerechnet.** Beeinflussen dieselben Geldgeber auch die Parolen der Parteien, dann verdeckt die Parteistärke einen Teil der Wirkung.
- **Bundesrat und Rechtsform sind nicht trennbar.** Seit 2013 lehnte der Bundesrat jede Volksinitiative im Datensatz ab und befürwortete jede andere Vorlage. Die 79 % erreicht also auch die einfache Regel «Initiativen scheitern, Behördenvorlagen gehen durch».
- **Inserate sind nicht die ganze Kampagne.** Plakate, Online-Werbung und Versände fehlen. Die Zahl der Inserate nimmt laut Année Politique Suisse [seit 2020 deutlich ab](https://swissvotes.ch/attachments/5c92d3d2c9c0fa13d478622d0be53e255b6203c2536eb8462124b5725d04476c).
- **Beim Geld gibt es Lücken.** Offenlegen muss nur, wer [mehr als 50 000 Franken](https://www.srf.ch/news/schweiz/urnengang-vom-27-september-fast-acht-millionen-franken-fuer-den-abstimmungskampf-budgetiert) aufwendet. Die Angaben stammen [von den Kampagnen selbst](https://swissvotes.ch/page/dataset/codebook-de.pdf). Ab Juni 2026 fehlen sie im Datensatz noch.
- **Keine Aussage über einzelne Personen.** Die Daten beschreiben Vorlagen, nicht Stimmende.

## Gegenargumente und andere Studien

Mit ⚠ markierte Studien konnten nicht im Volltext geprüft werden. Die Angaben beruhen auf Zusammenfassungen oder Auszügen und sind entsprechend unsicher.

- **Geld wirkt doch.** ⚠ [Jaquet, Sciarini und Gava](https://archive-ouverte.unige.ch/unige:148423) untersuchten 323 eidgenössische Vorlagen und finden, dass Kampagnenausgaben beiden Lagern nützen, den Herausforderern der Regierung sogar stärker. Auch sie betonen, wie wichtig das Parteienbündnis hinter der Regierung ist. Sie nutzen mehr Vorlagen und eine andere Messung.
- **Sehr grosse Kampagnen könnten eine Ausnahme sein.** ⚠ [Zumofen (2016, Universität Bern)](https://www.anneepolitique.swiss/static_files/2016_zumofen.pdf) nutzte in einer Masterarbeit für 2013 bis 2015 Inserate aus derselben Sammlung, verglich aber ähnliche Kantone. Insgesamt zeigt die Arbeit keinen klaren Effekt, bei Kampagnen mit mehr als 1200 Inseraten aber einen deutlichen. Dieser Befund beruht auf nur 22 Kantonsvergleichen.
- **Werbung kann einzelne Menschen überzeugen.** ⚠ [Barbieri](https://onlinelibrary.wiley.com/doi/10.1111/spsr.70056) findet bei einer Klimavorlage Wirkungen, aber vor allem bei Personen, die sehr viel Werbung sehen konnten. Eine Wirkung auf Einzelne kann in einem Vergleich ganzer Vorlagen unsichtbar bleiben.
- **Beide Seiten heben sich auf.** Wenn beide Lager werben, kann sich die Wirkung ausgleichen. «Kein Zusammenhang» hiesse dann nicht «keine Wirkung».
- **Geld wirkt früher.** Zum Beispiel beim Sammeln von Unterschriften oder bei der Frage, welche Themen überhaupt vors Volk kommen. Das misst diese Studie nicht.
- **Ähnlicher Befund.** [Le Temps](https://www.letemps.ch/en/switzerland/in-charts-does-money-buy-happiness-in-politics-a-comparison-of-campaign-budgets-in-recent-federal-votes) verglich im November 2026 die Budgets von 24 Vorlagen: Breite Bündnisse und die Haltung des Bundesrats zählten mehr als Budgets, Geld sei nur selten entscheidend (gelesen bis zur Bezahlschranke).

## Fazit

Wer wissen will, wie eine Abstimmung ausgeht, schaut besser auf die Parteien und den Bundesrat als auf die Zahl der Inserate. Dass Werbung Abstimmungen *kauft*, lässt sich mit diesen Daten nicht zeigen. Dass sie *nichts* bewirkt, lässt sich damit aber auch nicht zeigen.

## Nachrechnen

Der [Rechenweg](RECHENWEG.md) erklärt jeden Schritt mit einem Beispiel. Code, Daten und alle Tabellen liegen bei.

**Datenquelle:** Swissvotes (2026). *Swissvotes – die Datenbank der eidgenössischen Volksabstimmungen.* Année Politique Suisse, Universität Bern. Online: www.swissvotes.ch. Abgerufen am 30.12.2026.

**Lizenz:** Text und Grafiken [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de), Aaron Veider, politswiss.ch. Code MIT.

> ## Meinung des Autors
>
> *Persönliche Empfehlung von Aaron Veider. Das ist eine Wertung, kein Ergebnis der Studie und nicht Teil des neutralen PolitSwiss-Angebots.*
>
> **Geld sollte nicht ganze Abstimmungen entscheiden.**
>
> **Empfehlung: mehr Transparenz.** Kampagnen sollen ihre Finanzierung schon unterhalb der heutigen Schwelle von [50 000 Franken](https://www.srf.ch/news/schweiz/urnengang-vom-27-september-fast-acht-millionen-franken-fuer-den-abstimmungskampf-budgetiert) offenlegen müssen.
>
> **Verhältnis zur Studie:** Die Studie zeigt nicht, dass Geld heute Abstimmungen entscheidet. Sie kann es für knappe Abstimmungen aber auch nicht ausschliessen. Ein Grund dafür sind Lücken in den Daten: Was unter der Schwelle liegt, bleibt unsichtbar. Mehr Transparenz würde den Einfluss von Geld nicht verhindern, aber besser überprüfbar machen.
>
> **Preis und Gegenposition:** Kleine Komitees hätten mehr Aufwand. Kampagnen brauchen zudem Geld, um Stimmberechtigte überhaupt zu erreichen und zu informieren, und wer dafür bezahlt, beteiligt sich an der politischen Debatte. Man kann deshalb auch finden, dass die heutige Schwelle genügt.
