"""Slovenský text článku. Čísla sa berú zo slovníka výsledkov `k` (rovnako ako v content_en.py)."""
from content_en import AGENT_NAMES, REFERENCES, cell_values
from fmt import integer, num

L = "sk"


def pct(x, d=1):
    from fmt import pct as _p
    return _p(x, d, L)


def n2(x, d=2):
    return num(x, d, L)


def i_(x):
    return integer(x, L)


def pval(p):
    from fmt import pval as _p
    return _p(p, L)


def ci(row):
    from fmt import ci as _c
    return _c(row, L).replace("95% CI", "95 % IS")


def agent_rows(k):
    d = k["rq1_descriptive"]
    rows = []
    for _, r in d.iterrows():
        name = {"ALL AGENTS": "**Všetci agenti**", "human": "**Človek**"}.get(
            r["agent_group"], AGENT_NAMES.get(r["agent_group"], r["agent_group"]))
        rows.append([name, i_(r["prs"]), i_(r["repos"]), i_(r["bug_inducing"]), pct(r["bug_inducing_rate"]),
                     n2(r["median_additions"], 0), n2(r["median_days_to_first_fix"], 1)])
    return sorted(rows, key=lambda row: (row[0] == "**Človek**", row[0] == "**Všetci agenti**"))


TYPE_SK = {"functional/logic": "funkčná/logická", "edge case / validation": "hraničný prípad / validácia",
           "API misuse / type error": "zlé použitie API / typová chyba", "configuration/build": "konfigurácia/build",
           "dependency": "závislosti", "concurrency": "súbežnosť", "memory/resource": "pamäť/zdroje",
           "security": "bezpečnosť", "performance": "výkon", "UI/UX": "UI/UX"}

METRIC_SK = {
    "Reviewer comments per PR": "Komentáre recenzentov na PR",
    "Human reviewer comments per PR": "Komentáre ľudských recenzentov na PR",
    "AI review-bot comments per PR": "Komentáre AI review botov na PR",
    "Distinct human reviewers": "Počet ľudských recenzentov",
    "Hours from opening to merge": "Hodiny od otvorenia po merge",
    "Merged without any review": "Zlúčené bez akéhokoľvek review",
    "PRs with a review-caught defect": "PR s chybou zachytenou v review",
    "... caught by a human reviewer": "... zachytenou človekom",
    "PRs with an escaped bug": "PR s chybou, ktorá unikla",
    "PRs with a post-release bug": "PR s chybou po vydaní (release)",
}


def s_(word):
    """Preposition s/so before an instrumental adjective (so before s, z, š, ž)."""
    return f"{'so' if word[0] in 'szšž' else 's'} {word}m"


def ev(v):
    return "zanedbateľný" if v < 0.1 else "malý" if v < 0.3 else "stredný" if v < 0.5 else "veľký"


def ed(d):
    d = abs(d)
    return "zanedbateľný" if d < 0.147 else "malý" if d < 0.33 else "stredný" if d < 0.474 else "veľký"


def write(P, k):
    r1, r2, r3, ds, sv = k["rq1"], k["rq2"], k["rq3"], k["dataset"], k["szz_validation"]
    f = k["funnel"]
    gee, rl, pa = r1["gee"], r1["repo_level"], r1["gee_per_agent"]
    rob = {r["analysis"].split(" (n=")[0]: r for r in r1["robustness"]}
    no_cc = rob.get("Without Claude Code PRs")
    label_only = rob.get("Only label-based bug fixes")
    pure = rob.get("Only pure agent PRs (no human commits)")
    cmh = next((v for kk, v in rob.items() if kk.startswith("CMH")), None)
    sig = gee["p_value"] < 0.05
    sig_lower = [r for k_, r in rob.items() if not k_.startswith("Main") and r["p_value"] < 0.05 and r["odds_ratio"] < 1]
    higher = gee["odds_ratio"] > 1
    inten = {r["metric"]: r for r in r3.get("intensity", [])}
    esc = {r["group"]: r for r in r3.get("escape", [])}
    m3 = r3.get("models", {})
    man = r2.get("manual", {})
    big = set(k["rq1_descriptive"].query("prs >= 100")["agent_group"])
    pa_big = {a: v for a, v in pa.items() if a in big}
    worst = max(pa_big.items(), key=lambda kv: kv[1]["odds_ratio"])
    sig_best = {a: v for a, v in pa_big.items() if v["p_holm"] < 0.05 and v["odds_ratio"] < 1}
    best = min((sig_best or pa_big).items(), key=lambda kv: kv[1]["odds_ratio"])
    A = lambda a: AGENT_NAMES.get(a, a)  # noqa: E731

    P.title("Zavádzajú pull requesty od AI agentov viac chýb? Vznik, závažnosť a odhalenie chýb v kóde "
            "generovanom AI agentmi v open-source repozitároch",
            "Bc. Miroslav Moravčík", "ESS – Empirické softvérové inžinierstvo, výskumná štúdia (variant B: MSR)")

    abstract = (
        f"Autonómni AI agenti na programovanie, napríklad GitHub Copilot, OpenAI Codex, Claude Code, Cursor a Devin, dnes "
        f"otvárajú pull requesty (PR) v open-source projektoch pod rozpoznateľnými účtami. Využívame to ako spoľahlivý "
        f"údaj o tom, že kód vytvorila AI, a skúmame, či takýto kód zavádza viac chýb, aké chyby to sú a či ich odhalí "
        f"code review. Z {i_(f['01_candidate_repos'])} repozitárov s agent PR v dátovej sade AIDev sme získali "
        f"{i_(r1['prs'])} zlúčených PR ({i_(r1['agent_prs'])} od agentov, {i_(r1['human_prs'])} od ľudí) z "
        f"{r1['repos']} repozitárov, algoritmom SZZ sme dohľadali zmeny, ktoré chyby zaviedli, a porovnali sme agent "
        f"a ľudské PR *v rámci tých istých repozitárov*. Do 180 dní sa ako chybových prejavilo {pct(r1['rate_agent'])} "
        f"agent PR a {pct(r1['rate_human'])} ľudských PR; po zohľadnení veľkosti PR a skúseností autora bol pomer šancí "
        f"{n2(gee['odds_ratio'])} ({pval(gee['p_value'])}). Efekt sa medzi agentmi výrazne líšil: najvyššiu šancu mali "
        f"PR od {A(worst[0])} (OR = {n2(worst[1]['odds_ratio'])})"
        + (f" a bez Claude Code bol rozdiel OR = {n2(no_cc['odds_ratio'])} ({pval(no_cc['p_value'])})" if no_cc else "")
        + f". Na úrovni repozitárov podiel agent PR nesúvisel s hustotou opráv chýb (Spearman ρ = "
          f"{n2(rl['rho_density'])}, {pval(rl['p_density'])}). ")
    if r2:
        abstract += (f"Typy chýb sa líšili {s_(ev(r2['cramers_v']))} efektom (Cramérovo V = {n2(r2['cramers_v'])}) a "
                     + (f"závažnosť {s_(ed(r2['cliffs_delta']))} efektom" if r2['p_severity'] < 0.05
                        else "závažnosť sa významne nelíšila")
                     + f" (Cliffova δ = {n2(r2['cliffs_delta'])}). ")
    if inten:
        nr = inten["Merged without any review"]
        abstract += (f"Agent PR boli zlúčené bez akéhokoľvek review v {pct(nr['agent_mean'])} prípadov (ľudské "
                     f"{pct(nr['human_mean'])}). Ak bola chyba pozorovateľná, v oboch skupinách sa väčšinou zachytila v review, "
                     f"uniknuté chyby sa však zvyčajne dostali do vydanej verzie. ")
    abstract += "Dáta a skripty sú dostupné v repozitári projektu."
    P.abstract("Abstrakt.", abstract, "Kľúčové slová:",
               "AI agenti na programovanie, pull requesty, SZZ, zmeny zavádzajúce chyby, code review, "
               "dolovanie softvérových repozitárov")

    # ------------------------------------------------------------------ 1
    P.h1("1  Úvod")
    P.p("AI nástroje na generovanie kódu sa posunuli od dopĺňania kódu k *autonómnym agentom*. Agent dostane issue, "
        "napíše zmenu, spustí testy a otvorí pull request. Od roku 2025 prispievajú takíto agenti (GitHub Copilot "
        "coding agent, OpenAI Codex, Devin, Cursor, Claude Code, Google Jules) do tisícov verejných repozitárov. "
        "Správcovia projektov musia rozhodnúť, či takéto príspevky prijmú a ako dôkladne ich budú kontrolovať. Doterajšie "
        "poznatky o kvalite AI kódu však pochádzajú najmä z benchmarkov a kontrolovaných úloh [1–4] alebo z nepriamych "
        "ukazovateľov, ako sú varovania statickej analýzy a zložitosť [8]. Oveľa menej sa vie o *skutočných chybách*, "
        "ktoré AI zmeny zavádzajú v reálnych projektoch.")
    P.p("Staršie štúdie nevedeli spoľahlivo určiť, ktorý kód vytvorila AI. Opierali sa o zmienky o ChatGPT alebo o "
        "odkazy na konverzácie [6, 7]. Pri agent PR je to inak: otvárajú ich botí účty, z typických vetiev alebo "
        "so strojovo čitateľným podpisom. Spolu s dátovou sadou AIDev [9] to po prvý raz umožňuje určiť autorstvo AI na "
        "úrovni jednotlivých zmien.")
    P.p("Zadanie sa pýta, či repozitáre s vysokým podielom AI PR majú vyššiu hustotu chýb po vydaní, ako sa líši typ a "
        "závažnosť chýb a či sa chyby v AI kóde odhalia v code review alebo až po nasadení. Porovnanie celých "
        "repozitárov však skresľuje veľkosť, vek, doména a testovacia kultúra projektu. Preto odpovedáme hlavne "
        "*v rámci repozitárov* (agent vs. ľudské PR v tom istom projekte) a porovnanie repozitárov ponechávame ako "
        "doplnkovú analýzu:")
    P.bullets([
        "**RQ1 (hustota chýb):** Zavádzajú zlúčené agent PR chyby častejšie ako ľudské PR v tých istých repozitároch? "
        "Majú repozitáre s vyšším podielom agent PR vyššiu hustotu opráv chýb?",
        "**RQ2 (typ a závažnosť):** Líšia sa chyby z agent PR typom a závažnosťou od chýb z ľudských PR?",
        "**RQ3 (odhalenie):** Odhalí sa chyba v agent PR už počas code review, alebo unikne po zlúčení až do vydanej "
        "verzie?",
    ])
    P.p("**Prínosy.** (i) Reprodukovateľný postup, ktorý algoritmom SZZ prepojí agent PR s neskoršími opravami chýb; "
        "(ii) porovnanie v rámci repozitárov s kontrolou veľkosti a skúseností a s viacerými testami robustnosti; "
        "(iii) porovnanie typu a závažnosti zavedených chýb; (iv) analýza intenzity review, chýb zachytených v review "
        "a chýb po vydaní. Skripty, konfigurácia a testy sú verziované v git repozitári.")

    # ------------------------------------------------------------------ 2
    P.h1("2  Súvisiace práce")
    P.p("**Kvalita AI kódu.** Pearce a kol. [1] ukázali, že približne 40 % návrhov Copilota v bezpečnostne citlivých "
        "scenároch bolo zraniteľných. Nguyen a Nadi [2] hodnotili správnosť návrhov Copilota na úlohách z LeetCode. "
        "Tambon a kol. [3] zostavili taxonómiu desiatich vzorov chýb v kóde z LLM (napr. nepochopenie zadania, "
        "chýbajúci hraničný prípad, vymyslený objekt) a Liu a kol. [4] opísali problémy kvality kódu z ChatGPT. Tieto "
        "štúdie používajú kontrolované úlohy, nie udržiavané projekty.")
    P.p("**AI kód v reálnych repozitároch.** Fu a kol. [5] našli bezpečnostné slabiny v štvrtine až tretine úryvkov "
        "kódu od Copilota v projektoch na GitHube. Grewal a kol. [6] a Tufano a kol. [7] skúmali používanie ChatGPT "
        "podľa odkazov a zmienok. He a kol. [8] metódou difference-in-differences zistili, že zavedenie Cursora prinesie "
        "dočasné zrýchlenie vývoja, ale trvalý nárast varovaní statickej analýzy a zložitosti. Li a kol. [9] zverejnili "
        "AIDev, dátovú sadu stoviek tisíc agent PR, a ukázali, že agent PR sa prijímajú menej často ako ľudské. Watanabe "
        "a kol. [10] skúmali PR od Claude Code a zistili, že veľká časť z nich potrebuje pred zlúčením úpravy od "
        "človeka. Žiadna z týchto štúdií nesleduje, aké chyby agent PR neskôr spôsobia.")
    P.p("**Zmeny zavádzajúce chyby.** Algoritmus SZZ [11, 12] nájde commit, ktorý zaviedol chybu, pomocou "
        "`git blame` na riadkoch zmenených pri oprave. Jeho presnosť závisí od varianty a od šumu pri hľadaní opráv "
        "[13, 15], preto vzorku overujeme ručne. Metriky zmien, ako veľkosť a skúsenosti autora, dobre predpovedajú "
        "chyby [14] a slúžia nám ako kontrolné premenné. Typy chýb vychádzajú z taxonómií Tana a kol. [16] a "
        "Catolina a kol. [17], doplnených o [3].")

    # ------------------------------------------------------------------ 3
    P.h1("3  Návrh štúdie")
    P.figure(k["fig"] / "pipeline.png", "Prehľad spracovania dát.", "Obrázok", width=15)
    P.h2("3.1  Agent PR a výber repozitárov")
    P.p(f"Agent PR pochádzajú z dátovej sady AIDev [9] (verzia v4, podmnožina AIDev-pop, teda repozitáre s viac ako "
        f"100 hviezdami). Ponechali sme PR zlúčené od {ds.get('window_start', '2025-05-01')} do "
        f"{ds.get('window_end', '2026-03-31')}. Históriu a opravy sme sledovali do {ds.get('cutoff_date', '2026-10-01')}, "
        f"takže každý PR má presne {ds.get('followup_days', 180)} dní na prejavenie chyby (bez skreslenia novších PR). "
        f"Tabuľka 1 ukazuje postup výberu. Z {i_(f['01_has_release_or_tag'])} vhodných repozitárov sme "
        f"zobrali {i_(f['01b_study_sample'] - 5 - f.get('01b_larger_added', 0))} repozitárov menších ako 500 MB a s "
        f"menej ako 5 000 zlúčenými PR (zber a klonovanie všetkých neboli realizovateľné), pridali 5 pilotných repozitárov"
        + (f" a {f['01b_larger_added']} väčších repozitárov (nad limitom, vybrané pre veľký počet PR; do "
           f"{i_(-(-k['larger']['disk_mb'].max() // 1))} MB a {i_(k['larger']['merged_prs'].max())} zlúčených PR)" if f.get('01b_larger_added') else "")
        + f". Vyradili sme repozitáre s menej ako 10 agent alebo "
        f"10 ľudskými PR v okne. Zostalo **{r1['repos']} repozitárov**.")
    rows = [
        ["Repozitáre so zlúčenými agent PR v okne (AIDev v4)", i_(f["01_candidate_repos"])],
        ["Nie je fork", i_(f["01_pre_not_fork"])],
        ["Hlavný jazyk Python, TypeScript, JavaScript, Java alebo Go", i_(f["01_pre_language"])],
        ["≥ 10 zlúčených agent PR", i_(f["01_pre_agent_prs>=10"])],
        ["Dostupný, nearchivovaný, ≥ 100 hviezd, zapnuté issues", i_(f["01_issues_enabled"])],
        ["Má release alebo tag", i_(f["01_has_release_or_tag"])],
        ["Pod 500 MB a 5 000 PR (+ 5 pilotných a väčšie repozitáre)", i_(f["01b_study_sample"])],
        ["≥ 10 agent a ≥ 10 ľudských PR v okne (finálne)", i_(r1["repos"])],
    ]
    P.table(["Krok výberu", "Repozitáre"], rows, "Postup výberu repozitárov.", "Tabuľka", widths=[12, 3])
    P.p("**Klasifikácia PR.** Každý zlúčený PR vybraných repozitárov (nielen tie z AIDev) sme zaradili podľa vlastných "
        "signálov v súbore `config/agents.yaml`. Autor je účet agenta (napr. *Copilot*, *devin-ai-integration*), "
        "vetva začína *codex/* alebo *cursor/*, alebo popis PR či commit obsahuje podpis nástroja (napr. *Generated "
        "with Claude Code*, *Co-Authored-By: Claude*). Inú automatizáciu (Dependabot, Renovate, …) sme vyradili. "
        f"Vyradili sme aj ľudské PR, ktoré spomínajú AI nástroj ({pct(ds.get('excluded_share_of_human', 0))} ľudských "
        "PR), lebo môžu obsahovať AI kód. Pre PR v období pokrytom AIDev naše signály našli 3 270 z 3 279 PR "
        "označených v AIDev (99,7 %) a 1 097 ďalších agent PR. Novšie PR rozpoznávajú už len naše signály.")
    P.h2("3.2  Opravy chýb a PR, ktoré chybu zaviedli (SZZ)")
    P.p(f"Commit na hlavnej vetve považujeme za *opravu chyby*, ak PR, ktorý ho zlúčil, má štítok bug alebo uzatvára "
        f"issue so štítkom bug (vyššia presnosť), alebo ak názov commitu či PR obsahuje kľúčové slovo opravy (fix, bug, "
        f"defect, crash, regression, …) a nejde o opravu preklepu, lintra, dokumentácie či testov. Algoritmus B-SZZ "
        f"[11] sme implementovali priamo nad gitom. Pre každú opravu sa zmazané alebo zmenené riadky zdrojového kódu "
        f"(bez bielych znakov, prázdnych riadkov a komentárov, bez testov, dokumentácie a cudzieho kódu, najviac 50 "
        f"súborov) dohľadajú cez `git blame` v predchádzajúcej revízii. Nájdený commit priradíme k PR, ktorý ho "
        f"zlúčil. Prepojenie platí, ak oprava prišla po zlúčení a do 180 dní a ak súvisiace issue nebolo nahlásené už "
        f"pred zlúčením. Našli sme {i_(ds.get('fix_commits', 0))} opravných commitov a "
        f"{i_(ds.get('valid_pairs', 0))} platných dvojíc (oprava, PR so chybou).")
    if sv.get("agent"):
        P.p(f"**Ručná validácia.** Na náhodnej vzorke {sv['n']} prepojení ({sv['agent']['n']} v každej skupine) sme posúdili, či "
            f"označený riadok naozaj prispel k opravenej chybe. Presnosť bola {pct(sv['agent']['precision'], 0)} pre "
            f"agent PR a {pct(sv['human']['precision'], 0)} pre ľudské PR (rozdiel {pval(sv.get('p_difference'))}). "
            f"Chybovosť SZZ sa teda medzi skupinami významne nelíši, čo je pre porovnanie podstatné.")
    P.h2("3.3  Analýza")
    P.p("**RQ1.** Jednotkou je zlúčený PR a sledujeme, či je *chybový* (má aspoň jedno platné SZZ prepojenie). "
        "Používame logistický model GEE zoskupený podľa repozitára (porovnanie v rámci repozitára), s kontrolou "
        "logaritmu pridaných riadkov, zmenených súborov a počtu predchádzajúcich PR autora [14]. Uvádzame pomery šancí "
        "(OR) s 95 % intervalmi spoľahlivosti, modely pre jednotlivých agentov s Holmovou korekciou, opravy na 1000 "
        "pridaných riadkov (Mann-Whitney U, Cliffova δ) a testy robustnosti: len opravy podľa štítku, len *čisté* "
        "agent PR bez ľudských commitov, PR bez Claude Code, Cochranov-Mantelov-Haenszelov (CMH) odhad cez vrstvy "
        "repozitár × kvartil veľkosti a vynechanie vždy jedného repozitára. Na úrovni repozitárov používame "
        "Spearmanovu koreláciu medzi podielom agent PR a počtom opravných commitov na 1000 pridaných riadkov.")
    P.p("**RQ2.** Jednotkou je chyba, teda dvojica (opravný commit, PR so chybou). Správu commitu, názov a popis "
        "opravného PR a názvy a štítky uzatvorených issues kódujeme transparentnými pravidlami "
        "(`config/bug_taxonomy.yaml`) do desiatich typov podľa [3, 16, 17] a štyroch úrovní závažnosti: S1 kritická "
        "(pád, strata dát, bezpečnosť, blokuje používateľov), S2 závažná (nesprávne správanie, predvolená), S3 menšia "
        "(existuje obchádzka, zriedkavý prípad) a S4 triviálna (kozmetika, text správy). Štítky priority a závažnosti "
        "majú prednosť pred kľúčovými slovami. Na zaslepenej stratifikovanej vzorke sme kódovali ručne a merali zhodu "
        "s pravidlami (Cohenovo κ). Typy porovnávame testom χ² s Cramérovým V a závažnosť testom Mann-Whitney U s "
        "Cliffovou δ.")
    P.p("**RQ3.** Pre PR s aktivitou v review sme stiahli review, komentáre k riadkom aj bežné komentáre. Komentár od "
        "niekoho iného ako autor PR (bez CI botov, AI review boty počítame zvlášť) *hlási chybu*, ak zodpovedá "
        "pravidlu v `config/review.yaml`, overenému na ručne kódovanej vzorke. Chyba je *zachytená*, ak po takom "
        "komentári prišiel do PR nový commit. Chyba *unikla*, ak je PR chybový (RQ1), a je *po vydaní*, ak niektorý "
        "git tag obsahuje chybový PR a je predkom opravy, teda chyba bola vydaná v release skôr, než sa opravila. "
        "Podiel únikov = uniknuté / (zachytené + uniknuté).")

    # ------------------------------------------------------------------ 4
    P.h1("4  Výsledky")
    P.p(f"Výsledný dataset obsahuje {i_(r1['prs'])} zlúčených PR v {r1['repos']} repozitároch: {i_(r1['agent_prs'])} "
        f"agent PR a {i_(r1['human_prs'])} ľudských PR (tabuľka 2). Agent PR vytvorili hlavne "
        + ", ".join(f"{A(a)} ({i_(n)})" for a, n in sorted(ds.get("agent_prs_by_agent", {}).items(), key=lambda kv: -kv[1]))
        + ".")
    if ds.get("bug_reports"):
        P.p(f"V sledovanom období mali repozitáre {i_(ds['commits_in_window'])} commitov na hlavnej vetve, "
            f"{i_(ds['fix_commits'])} opravných commitov a {i_(ds['bug_reports'])} bug reportov (issues so štítkom bug "
            f"uzavreté zlúčeným PR; medián času od nahlásenia po uzavretie {n2(ds['median_days_to_close_bug'], 1)} dňa "
            f"v repozitári). Tabuľka po repozitároch (názov, jazyk, commity, PR, agent PR, bug reporty, čas do "
            f"uzavretia) je súčasťou replikačného balíka (`results/repo_table.csv`).")
    P.table(["Skupina", "PR", "Repo", "Chybové", "Podiel", "Medián pridaných riadkov", "Medián dní do opravy"],
            agent_rows(k), "Zlúčené PR v sledovanom období a podiel chybových PR (180-dňové sledovanie).", "Tabuľka",
            widths=[3.2, 1.8, 1.6, 2.2, 1.6, 2.6, 2.6])
    rt = k["repo_table"]
    if len(rt):
        by_lang = rt.groupby("language").agg(repos=("repo", "size"), prs=("merged_prs", "sum"),
                                             agent=("agent_prs", "sum"), human=("human_prs", "sum"),
                                             bugs=("bug_reports", "sum")).sort_values("prs", ascending=False)
        P.p(f"Tabuľka {P.tab_no + 1} sumarizuje repozitáre podľa hlavného jazyka.")
        P.table(["Jazyk", "Repozitáre", "Zlúčené PR", "Agent PR", "Ľudské PR", "Bug reporty"],
                [[lang, i_(r["repos"]), i_(r["prs"]), i_(r["agent"]), i_(r["human"]), i_(r["bugs"])]
                 for lang, r in by_lang.iterrows()],
                "Repozitáre a zlúčené PR v sledovanom období podľa hlavného jazyka.", "Tabuľka")
        top = rt.sort_values("merged_prs", ascending=False).head(12)
        P.p(f"Tabuľka {P.tab_no + 1} uvádza {len(top)} repozitárov s najviac zlúčenými PR v sledovanom období spolu "
            f"s údajmi o projekte, ktoré vyžaduje návrh štúdie (jazyk, commity, PR, agent PR, bug reporty a opravné "
            f"commity).")
        P.table(["Repozitár", "Jazyk", "Commity", "PR", "Agent PR", "Bug reporty", "Opravy"],
                [[r["repo"], r["language"] if isinstance(r["language"], str) else "–", i_(r["commits_in_window"]), i_(r["merged_prs"]), i_(r["agent_prs"]),
                  i_(r["bug_reports"]), i_(r["bug_fix_commits"])] for _, r in top.iterrows()],
                f"{len(top)} repozitárov s najviac zlúčenými PR v sledovanom období (všetkých {len(rt)} repozitárov je "
                f"v `results/repo_table.csv`).", "Tabuľka")

    P.h2("4.1  RQ1: Zavádzajú agent PR viac chýb?")
    P.p(f"Bez kontrolných premenných bolo chybových {pct(r1['rate_agent'])} agent PR a {pct(r1['rate_human'])} ľudských "
        f"PR (Fisherov exaktný test OR = {n2(r1['fisher_or'])}, {pval(r1['fisher_p'])}). Veľkosť PR najsilnejšie "
        f"predpovedá chyby [14] a projekty sa líšia, preto je dôležitý model v rámci repozitárov s kontrolou veľkosti: {ci(gee)}, {pval(gee['p_value'])} "
        f"(obrázok 2). "
        + (f"Agent PR majú teda {'vyššiu' if higher else 'nižšiu'} šancu zaviesť chybu ako porovnateľné ľudské PR v tom "
           f"istom repozitári. " if sig else "Rozdiel medzi agent a ľudskými PR nie je štatisticky významný. ")
        + "Modely pre jednotlivých agentov ukazujú veľké rozdiely: "
        + "; ".join(f"{A(a)} {ci(v)}, po Holmovej korekcii {pval(v['p_holm'])}" for a, v in pa.items()) + ".")
    P.figure(k["fig"] / "rq1_forest.png",
             "Pomery šancí, že PR je chybový (agent vs. ľudské PR v tom istom repozitári), s 95 % IS: hlavný model "
             "GEE, jednotliví agenti a testy robustnosti. Hodnoty nad 1 znamenajú, že agent PR sú chybové častejšie.",
             "Obrázok", width=15.5)
    P.p("**Robustnosť.** "
        + (f"Len s opravami podľa štítku {ci(label_only)} ({pval(label_only['p_value'])}). " if label_only else "")
        + (f"Pre čisté agent PR bez ľudského commitu ({i_(r1.get('pure_agent_prs', 0))} PR) {ci(pure)} "
           f"({pval(pure['p_value'])}). " if pure else "")
        + (f"Bez PR od Claude Code {ci(no_cc)} ({pval(no_cc['p_value'])}). " if no_cc else "")
        + (f"Stratifikovaný odhad CMH je {ci(cmh)} ({pval(cmh['p_value'])}). " if cmh else "")
        + f"Pri vynechaní vždy jedného repozitára je OR v rozmedzí {n2(r1['loo']['min_or'])} až "
          f"{n2(r1['loo']['max_or'])}. Chyby v agent PR sa opravili s mediánom {n2(r1['median_days_agent'], 0)} dní, "
          f"v ľudských PR {n2(r1['median_days_human'], 0)} dní. Počet opráv na 1000 pridaných riadkov sa "
          f"{'líšil len zanedbateľne' if abs(r1['kloc']['cliffs_delta']) < 0.147 else 'líšil'} (Cliffova δ = {n2(r1['kloc']['cliffs_delta'])}, {pval(r1['kloc']['p'])}).")
    rb = k["rq1_robustness"]
    if len(rb):
        rob_sk = {"Main model (GEE, all fixes)": "Hlavný model (GEE, všetky opravy)", "Only label-based bug fixes": "Len opravy podľa štítku", "Only pure agent PRs (no human commits)": "Len čisté agent PR (bez ľudských commitov)", "Without Claude Code PRs": "Bez PR od Claude Code"}
        P.table(["Analýza", "Agent PR", "OR", "95 % IS", "p"],
                [[rob_sk.get(r["analysis"], r["analysis"].replace("CMH, repo x size-quartile strata", "CMH, vrstvy repozitár × kvartil veľkosti")),
                  i_(r["agent_prs"]), n2(r["odds_ratio"]), f"{n2(r['ci_low'])}; {n2(r['ci_high'])}",
                  pval(r["p_value"]).replace("p = ", "").replace("p ", "")] for _, r in rb.iterrows()],
                "Hlavný model a testy robustnosti pre RQ1 (pomer šancí, že PR je chybový, agent vs. ľudské PR).",
                "Tabuľka")
    P.p(f"**Úroveň repozitárov.** V {rl['n']} repozitároch podiel agent PR významne nekoreloval s počtom opravných "
        f"commitov na 1000 pridaných riadkov (ρ = {n2(rl['rho_density'])}, {pval(rl['p_density'])}; obrázok 3) ani s "
        f"podielom chybových PR (ρ = {n2(rl['rho_rate'])}, {pval(rl['p_rate'])}). "
        + (f"Rozdiel ukázalo len rozdelenie podľa mediánu: repozitáre nad mediánom podielu agent PR (medián "
           f"{pct(rl['median_share'])}) mali vyššiu hustotu opráv ({n2(rl['density_high'])} vs. "
           f"{n2(rl['density_low'])}, {pval(rl['mw_p'])}, Cliffova δ = {n2(rl['cliffs_delta'])}), súvislosť na "
           f"úrovni repozitárov je teda nanajvýš slabá. " if rl['mw_p'] < 0.05 else
           f"Repozitáre nad mediánom podielu agent PR (medián {pct(rl['median_share'])}) nemali inú hustotu opráv "
           f"({pval(rl['mw_p'])}). ")
        + f"V repozitároch s "
        f"aspoň 10 agent a 10 ľudskými PR mali agent PR vyšší podiel chybových PR v {rl['repos_agent_worse']} z "
        f"{rl['repos_compared']} repozitárov.")
    P.figure(k["fig"] / "rq1_repo_level.png",
             "Úroveň repozitárov: podiel agent PR vs. opravné commity na 1000 pridaných riadkov (veľkosť bodu = počet PR).",
             "Obrázok", width=13)
    P.box(f"**Odpoveď na RQ1.** V rámci tých istých repozitárov a po zohľadnení veľkosti a skúseností autora "
          + (f"boli agent PR chybové {'častejšie' if higher else 'zriedkavejšie'} ako ľudské PR ({ci(gee)}, "
             f"{pval(gee['p_value'])})." if sig else
             f"sa agent PR v miere zavádzania chýb významne nelíšili od ľudských PR ({ci(gee)}, {pval(gee['p_value'])}).")
          + f" Výsledok závisí od agenta: najvyššiu šancu má {A(worst[0])} (OR = {n2(worst[1]['odds_ratio'])})"
          + (f", bez PR od Claude Code je OR {n2(no_cc['odds_ratio'])} ({pval(no_cc['p_value'])})" if no_cc else "")
          + (f"; v {len(sig_lower)} testoch robustnosti (CMH, bez Claude Code, čisté agent PR) boli agent PR {'dokonca ' if sig else ''}"
             f"významne menej chybové" if sig_lower else "")
          + f". Na úrovni repozitárov podiel agent PR významne nekoreluje s hustotou opráv chýb "
            f"(ρ = {n2(rl['rho_density'])}, {pval(rl['p_density'])}).")

    P.h2("4.2  RQ2: Typ a závažnosť zavedených chýb")
    if r2:
        types = k["rq2_types"]
        sig_types = types[types["p_holm"] < 0.05]
        top_a = types.sort_values("agent_share", ascending=False).iloc[0]["type"]
        top_h = types.sort_values("human_share", ascending=False).iloc[0]["type"]
        P.p(f"Analyzovali sme {i_(r2['n_agent'])} chýb zavedených agent PR a {i_(r2['n_human'])} chýb zavedených "
            f"ľudskými PR. Najčastejším typom bol "
            + (f"{TYPE_SK.get(top_a, top_a)} v oboch skupinách" if top_a == top_h else
               f"{TYPE_SK.get(top_a, top_a)} u agentov a {TYPE_SK.get(top_h, top_h)} u ľudí")
            + f" (obrázok 4). Rozdelenie typov sa líši "
            + ("významne" if r2["p_chi2"] < 0.05 else "len mierne a nevýznamne")
            + f" (χ² = {n2(r2['chi2'], 1)}, df = {r2['dof']}, {pval(r2['p_chi2'])}, Cramérovo V = {n2(r2['cramers_v'])}, "
              f"teda {ev(r2['cramers_v'])} efekt). "
            + (("Po Holmovej korekcii sa líšia typy: " + "; ".join(
                f"{TYPE_SK.get(t['type'], t['type'])} ({pct(t['agent_share'])} vs. {pct(t['human_share'])})"
                for _, t in sig_types.iterrows()) + ".") if len(sig_types)
               else "Po Holmovej korekcii sa nelíši žiadny jednotlivý typ."))
        P.figure(k["fig"] / "rq2_types.png", "Typy chýb zavedených agent a ľudskými PR (kódovanie pravidlami, všetky "
                                             "chyby; názvy typov podľa taxonómie v angličtine).", "Obrázok", width=14)
        P.p(f"Tabuľka {P.tab_no + 1} uvádza počty všetkých desiatich typov s Fisherovým testom pre každý typ a "
            f"p-hodnotou po Holmovej korekcii.")
        P.table(["Typ chyby", "Agent", "Človek", "Podiel agent", "Podiel človek", "OR", "p (Holm)"],
                [[TYPE_SK.get(t["type"], t["type"]), i_(t["agent"]), i_(t["human"]), pct(t["agent_share"]),
                  pct(t["human_share"]), n2(t["odds_ratio"]), pval(t["p_holm"]).replace("p = ", "").replace("p ", "")]
                 for _, t in types.sort_values("agent_share", ascending=False).iterrows()],
                "Typy zavedených chýb (kódovanie pravidlami, všetky chyby).", "Tabuľka")
        P.p(f"Závažnosť: kritických alebo závažných (S1–S2) bolo {pct(r2['s1_s2_agent'])} chýb z agent PR a "
            f"{pct(r2['s1_s2_human'])} chýb z ľudských PR (obrázok 5; Mann-Whitney {pval(r2['p_severity'])}, Cliffova "
            f"δ = {n2(r2['cliffs_delta'])}, {ed(r2['cliffs_delta'])} efekt; záporná δ by znamenala závažnejšie chyby "
            f"agentov). "
            + (f"Na ručne kódovanej vzorke (n = {man['n']}) sa pravidlá zhodli s ručným kódovaním v "
               f"{pct(man['agree_type'], 0)} typov (κ = {n2(man['kappa_type'])}) a v {pct(man['agree_severity'], 0)} "
               f"závažností (vážené κ = {n2(man['kappa_severity_weighted'])}). Na ručnej vzorke sa "
               f"nelíšia významne ani typy ({pval(man['sample_p_chi2'])}), ani závažnosť ({pval(man['sample_p_severity'])}). "
               f"Pre len miernu zhodu treba rozdiely v typoch podľa pravidiel brať ako orientačné a overiť na väčšej "
               f"ručne kódovanej vzorke." if man else ""))
        P.figure(k["fig"] / "rq2_severity.png", "Závažnosť chýb zavedených agent a ľudskými PR.", "Obrázok", width=14)
        if man:
            P.p(f"Obrázky {P.fig_no + 1} a {P.fig_no + 2} ukazujú rovnaké porovnanie na ručne kódovanej vzorke "
                f"(n = {man['n']}).")
            P.figure(k["fig"] / "rq2_types_manual.png", "Typy chýb na ručne kódovanej vzorke.", "Obrázok", width=14)
            P.figure(k["fig"] / "rq2_severity_manual.png", "Závažnosť na ručne kódovanej vzorke.", "Obrázok", width=14)
        P.box(f"**Odpoveď na RQ2.** Chyby z agent a ľudských PR sú podobného druhu. Rozdelenie typov sa líši "
              f"{s_(ev(r2['cramers_v']))} efektom (V = {n2(r2['cramers_v'])}, {pval(r2['p_chi2'])})"
              + (" (po Holmovej korekcii sa líšia: " + ", ".join(TYPE_SK.get(t["type"], t["type"])
                                                             for _, t in sig_types.iterrows()) + ")" if len(sig_types) else "")
              + (f" a závažnosť {s_(ed(r2['cliffs_delta']))} efektom" if r2['p_severity'] < 0.05
                 else ", závažnosť sa významne nelíši") + f" (δ = {n2(r2['cliffs_delta'])}, "
                f"{pval(r2['p_severity'])}). Kritických alebo závažných je {pct(r2['s1_s2_agent'])} vs. "
                f"{pct(r2['s1_s2_human'])} chýb.")

    P.h2("4.3  RQ3: Zachytené v review, alebo uniknuté?")
    if r3:
        def row(metric):
            r = inten[metric]
            cells = cell_values(metric, r, lambda x: n2(x, 1), pct)
            return [METRIC_SK.get(metric, metric)] + [c.replace("(median)", "(medián)") for c in cells] + [pval(r["p_value"])]
        P.table(["Ukazovateľ (priemer, medián alebo podiel)", "Agent PR", "Ľudské PR", "Test"], [row(m) for m in inten],
                "Intenzita review a výsledky odhalenia (Mann-Whitney U pre počty, Fisherov test pre podiely).",
                "Tabuľka", widths=[7.5, 2.6, 2.6, 2.6])
        nr, ca = inten["Merged without any review"], inten["PRs with a review-caught defect"]
        pr_ = inten["PRs with a post-release bug"]
        P.p(f"Agent PR boli zlúčené bez komentára recenzenta aj bez schválenia v {pct(nr['agent_mean'])} prípadov, "
            f"ľudské PR v {pct(nr['human_mean'])} ({pval(nr['p_value'])}). Chyba bola zachytená v review (komentár "
            f"hlásiaci chybu a po ňom nový commit) v {pct(ca['agent_mean'])} agent PR a {pct(ca['human_mean'])} ľudských "
            f"PR ({pval(ca['p_value'])}). Podiel únikov bol {pct(esc['agent']['escape_ratio'])} pri agent PR a "
            f"{pct(esc['human']['escape_ratio'])} pri ľudských PR, takže v oboch skupinách sa väčšina pozorovateľných "
            f"chýb zachytila ešte pred zlúčením. Veľkú časť týchto chýb však nahlásili AI review boty; chybu zachytenú "
            f"človekom malo len {pct(inten['... caught by a human reviewer']['agent_mean'])} agent PR a "
            f"{pct(inten['... caught by a human reviewer']['human_mean'])} ľudských PR. Chybu, ktorá sa pred opravou dostala do vydanej verzie, zaviedlo "
            f"{pct(pr_['agent_mean'])} agent PR a {pct(pr_['human_mean'])} ľudských PR; spomedzi chybových PR je to "
            f"{pct(esc['agent']['post_release_share_of_escaped'])} vs. {pct(esc['human']['post_release_share_of_escaped'])}"
            + (f" (GEE {ci(m3['post_release | escaped'])}, {pval(m3['post_release | escaped']['p_value'])})."
               if "odds_ratio" in m3.get("post_release | escaped", {}) else ".")
            + (f" Po zohľadnení počtu komentárov recenzentov bola šanca uniknutej chyby pri agent PR "
               f"{ci(m3['escaped ~ agent + review'])} ({pval(m3['escaped ~ agent + review']['p_value'])})."
               if "odds_ratio" in m3.get("escaped ~ agent + review", {}) else "")
            + (f" Pravidlo na komentáre hlásiace chybu dosiahlo presnosť {pct(r3['comment_rule']['precision'], 0)} a "
               f"úplnosť {pct(r3['comment_rule']['recall'], 0)} na {r3['comment_rule']['n']} ručne kódovaných "
               f"komentároch." if r3.get("comment_rule") else ""))
        P.figure(k["fig"] / "rq3_detection.png", "Výsledky review a odhalenia chýb pre agent a ľudské PR.", "Obrázok",
                 width=14)
        er = k["rq3_escape"]
        if len(er):
            group_sk = {"agent": "Agenti spolu", "human": "Človek"}
            P.p(f"Tabuľka {P.tab_no + 1} rozdeľuje výsledky odhalenia chýb podľa agentov.")
            P.table(["Skupina", "Zachytené", "Uniknuté", "Podiel únikov", "Po vydaní"],
                    [[group_sk.get(r["group"], AGENT_NAMES.get(r["group"], r["group"])),
                      i_(r["caught_defects"]), i_(r["escaped_bugs"]), pct(r["escape_ratio"]),
                      pct(r["post_release_share_of_escaped"])] for _, r in er.iterrows()],
                    "Zachytené a uniknuté chyby podľa skupiny (po vydaní = podiel uniknutých chýb, ktoré sa pred "
                    "opravou dostali do vydanej verzie).", "Tabuľka", wide=False)
        hcm = inten["Human reviewer comments per PR"]
        P.box(f"**Odpoveď na RQ3.** Agent PR sú {'častejšie' if nr['agent_mean'] > nr['human_mean'] else 'zriedkavejšie'} "
              f"zlúčené bez akéhokoľvek review ({pct(nr['agent_mean'])} vs. {pct(nr['human_mean'])}) a rýchlejšie a "
              f"dostanú {'podobný počet' if abs(hcm['agent_mean'] / hcm['human_mean'] - 1) < 0.1 else ('menej' if hcm['agent_mean'] < hcm['human_mean'] else 'viac')} komentárov od ľudských reviewerov (priemer {n2(hcm['agent_mean'], 1)} vs. "
              f"{n2(hcm['human_mean'], 1)}). "
              f"Chyba bola zachytená v review v {pct(ca['agent_mean'])} agent PR vs. {pct(ca['human_mean'])} ľudských PR. "
              f"Podiel únikov bol {'podobný' if abs(esc['agent']['escape_ratio'] - esc['human']['escape_ratio']) < 0.05 else ('vyšší pri agent PR' if esc['agent']['escape_ratio'] > esc['human']['escape_ratio'] else 'nižší pri agent PR')} ({pct(esc['agent']['escape_ratio'])} vs. {pct(esc['human']['escape_ratio'])}), "
              f"väčšina pozorovateľných chýb sa teda zachytila pred zlúčením, najmä vďaka AI review botom, a približne "
              f"{pct(esc['agent']['post_release_share_of_escaped'], 0)} (agent) a "
              f"{pct(esc['human']['post_release_share_of_escaped'], 0)} (človek) uniknutých chýb sa pred opravou "
              f"dostalo do vydanej verzie.")

    # ------------------------------------------------------------------ 5
    P.h1("5  Diskusia")
    hc = inten.get("Human reviewer comments per PR", {})
    P.p("**Agenti nie sú jedna skupina.** "
        + (f"Agenti sa líšia: PR od {A(worst[0])} boli chybovejšie ako ľudské PR (OR = {n2(worst[1]['odds_ratio'])}, "
           f"po Holmovej korekcii {pval(worst[1]['p_holm'])}), zatiaľ čo PR od {A(best[0])} boli menej chybové "
           f"(OR = {n2(best[1]['odds_ratio'])}, po Holmovej korekcii {pval(best[1]['p_holm'])}). "
           if worst[1]["p_holm"] < 0.05 and worst[1]["odds_ratio"] > 1 else
           f"Žiadny agent nebol významne chybovejší ako ľudskí vývojári; najvyššiu šancu mal {A(worst[0])} "
           f"(OR = {n2(worst[1]['odds_ratio'])}, po Holmovej korekcii {pval(worst[1]['p_holm'])}) a spomedzi agentov s aspoň 100 PR najnižšiu {A(best[0])} "
           f"(OR = {n2(best[1]['odds_ratio'])}, po Holmovej korekcii {pval(best[1]['p_holm'])}). ")
        + ("PR od Claude Code otvárajú vývojári, ktorí agenta spúšťajú lokálne. Sú väčšie a menia viac súborov ako PR "
           "od Copilota alebo Codexu, ktoré často riešia malé, dobre zadané úlohy. " if worst[0] == "claude_code" else "")
        + "Štúdie a pravidlá, ktoré berú „AI kód“ ako jednu kategóriu, tieto rozdiely skrývajú. Záleží na konkrétnom "
          "agentovi aj na spôsobe použitia (autonómny agent od issue po PR vs. vývojár, ktorý agenta riadi).")
    if inten:
        nr = inten["Merged without any review"]
        P.p(f"**Dôsledky pre správcov a recenzentov.** Agent PR boli zlúčené bez akéhokoľvek review v "
            f"{pct(nr['agent_mean'])} prípadov oproti {pct(nr['human_mean'])} pri ľudských PR a dostali v priemere "
            f"{n2(hc.get('agent_mean'), 1)} komentárov od ľudských recenzentov (ľudské PR {n2(hc.get('human_mean'), 1)}). "
            "Review funguje, keď prebehne: v oboch skupinách sa väčšina pozorovateľných chýb zachytila pred zlúčením, "
            "uniknuté chyby sa však zvyčajne dostali do vydanej verzie. Lacnou poistkou je kontrolovať agent PR rovnako "
            "dôkladne ako ľudské namiesto rýchleho zlúčenia a vyžadovať testy pre zmenené správanie.")
    P.p("**Dôsledky pre tvorcov nástrojov a výskum.** Agent PR so strojovo čitateľným podpisom umožňujú rozsiahle "
        "štúdie dopadov. Jednotný podpis pre všetky nástroje by pomohol aj správcom. Pre výskum naše výsledky ukazujú, "
        "že kontrola veľkosti a porovnanie v rámci repozitárov sú nevyhnutné: jednoduché porovnania skresľujú rozdiely "
        "vo veľkosti PR a v projektoch, ktoré agentov používajú.")

    # ------------------------------------------------------------------ 6
    P.h1("6  Ohrozenia validity")
    P.p("**Konštruktová validita.** Kontrolná skupina znamená „nie je rozpoznateľne od agenta“, nie „bez AI“. Vývojári "
        "môžu používať dopĺňanie kódu alebo chat bez stopy v repozitári. Ľudské PR so zmienkou o AI sme vyradili a "
        "zvyšné skreslenie by rozdiel skôr zmenšovalo. Agent PR často upravuje aj človek (zmiešané autorstvo), čo rieši "
        "test robustnosti s čistými agent PR. SZZ a hľadanie opráv podľa kľúčových slov obsahujú šum [13, 15]. SZZ sme "
        "preto overili ručne pre každú skupinu a analýzu sme zopakovali len s opravami podľa štítku. Typ a závažnosť "
        "chýb sme kódovali pravidlami a overili ručným kódovaním. Ručné kódovanie robil jeden autor s pomocou LLM a "
        "malo by sa doplniť o druhého nezávislého hodnotiteľa. To isté platí pre ručnú validáciu SZZ.")
    P.p("**Vnútorná validita.** Agenti môžu dostávať iné (menšie, jednoduchšie) úlohy. Kontrolujeme veľkosť a skúsenosti "
        "autora, nie však typ úlohy. Skresleniu novších PR predchádza pevné 180-dňové okno. Nezlúčené agent PR "
        "neskúmame, výsledky teda platia pre kód, ktorý správcovia prijali. Meranie zachytených a uniknutých chýb v "
        "RQ3 pokrýva len chyby viditeľné v komentároch review alebo v neskorších opravách. Chyby opravené potichu pred "
        "review nevidíme. Pravidlo na komentáre hlásiace chybu má len strednú presnosť, absolútne počty chýb "
        "zachytených v review sú preto nadhodnotené. Keďže sa rovnaké pravidlo používa pre obe skupiny, porovnanie agent "
        "a ľudských PR je ovplyvnené menej. Podiel únikov kombinuje dve rôzne jednotky (komentáre hlásiace chybu a commity s opravou), preto ho treba čítať ako relatívne porovnanie skupín, nie ako absolútny podiel chýb.")
    P.p("**Vonkajšia validita a validita záverov.** Skúmame verejné projekty na GitHube v piatich jazykoch, "
        f"{r1['repos']} repozitárov vybraných podľa veľkosti (nie náhodnú vzorku všetkých projektov) a konkrétne obdobie (2025–2026). Nástroje sa rýchlo menia, výsledky sú teda "
        "snímkou stavu. Niektorí agenti majú málo PR, preto výsledky pre jednotlivých agentov uvádzame s intervalmi "
        "spoľahlivosti a Holmovou korekciou; odhad pre Jules stojí na 31 PR v 4 repozitároch a nie je interpretovateľný. V RQ2 môže byť jeden chybový PR spojený s viacerými opravami, chyby teda nie sú úplne nezávislé a p-hodnoty testu χ² sú optimistické, preto interpretujeme najmä veľkosti efektu. Zhoda pravidiel s ručným kódovaním bola len slabá (κ ≈ 0,3), rozdiely v jednotlivých typoch sú preto orientačné. Korelácie na úrovni repozitárov stoja na menšom počte repozitárov.")

    # ------------------------------------------------------------------ 7
    P.h1("7  Záver")
    concl = (f"Prepojili sme pull requesty od AI agentov s neskoršími opravami chýb v {r1['repos']} open-source "
             f"repozitároch. "
             + (f"Agent PR mali {'vyššiu' if higher else 'nižšiu'} šancu zaviesť chybu ako ľudské PR v tých "
                f"istých repozitároch ({ci(gee)})" if sig else
                f"Agent PR nezavádzali chyby významne častejšie ani zriedkavejšie ako ľudské PR v tých istých "
                f"repozitároch ({ci(gee)})") + f", s veľkými rozdielmi medzi agentmi "
             f"(najvyššiu šancu mal {A(worst[0])}). Podiel agent PR v repozitári významne nekoreloval s hustotou opráv chýb.")
    if r2:
        concl += (f" Typy a závažnosť zavedených chýb boli podobné ("
                  + (f"{ev(r2['cramers_v'])} efekt" if ev(r2['cramers_v']) == ed(r2['cliffs_delta'])
                     else f"{ev(r2['cramers_v'])} a {ed(r2['cliffs_delta'])} efekt") + ").")
    if inten:
        fewer = esc and esc["agent"]["escape_ratio"] > esc["human"]["escape_ratio"] + 0.05
        concl += (" Agent PR boli častejšie zlúčené bez review"
                  + (", menej ich chýb sa zachytilo v review" if fewer else
                     ", no v review sa zachytil podobný podiel ich pozorovateľných chýb")
                  + " a uniknuté chyby sa často dostali do vydanej verzie.")
    concl += (" Ďalšia práca by mala rozšíriť vzorku o viac repozitárov a o obdobie po konci pokrytia AIDev, doplniť "
              "druhého nezávislého hodnotiteľa ručného kódovania a skúmať aj nezlúčené agent PR a úlohy, ktoré agenti "
              "dostávajú.")
    P.p(concl)
    P.p("**Dostupnosť dát.** Skripty, konfigurácia, testy, súbory s ručným kódovaním a agregované výsledky sú v "
        "repozitári projektu https://github.com/mirek003/ess-ai-agent-bugs (`scripts/`, `config/`, `tests/`, `data/coding/`, `results/`) spolu so "
        "spracovanými dátami (`data/processed/`), z ktorých sa dajú všetky analýzy zopakovať bez GitHub API; surové "
        "odpovede API sú priložené k vydaniu (release) repozitára. Postup je krok za krokom opísaný v `README.md` a "
        "beží s pevným seedom.")
    P.references("Literatúra", REFERENCES)
