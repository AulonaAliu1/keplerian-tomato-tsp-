# Keplerian Tomato TSP

Ky projekt është punuar me Python për sfidën Keplerian Tomato Traveling Salesperson të ESA-s. Qëllimi është të gjendet një rrugë që viziton të gjitha objektivat në orbitë rreth Hënës nga një herë dhe përfundon sa më shpejt.

Për çdo kalim nga një objektiv te tjetri, programi provon kohë të ndryshme nisjeje dhe fluturimi dhe llogarit delta-v, që tregon sa duhet të ndryshojë shpejtësia. Çdo grup të dhënash ka kufijtë e vet për kohën dhe delta-v.

## Si ta hapësh projektin

Projektin mund ta ekzekutosh nga PowerShell ose nga terminali i integruar i VS Code. Zgjidh njërën nga këto mënyra për të hapur terminalin në dosjen ku ndodhet `main.py`.

- **PowerShell.** Hape dosjen e projektit në File Explorer, shkruaj `powershell` në shiritin e adresës dhe shtyp **Enter**.
- **VS Code.** Zgjidh **File → Open Folder**, hap dosjen e projektit dhe pastaj zgjidh **Terminal → New Terminal**.

Hapat e mëposhtëm janë të njëjtë për të dyja mënyrat.

1. Krijo dhe aktivizo mjedisin Conda. Skedari `environment.yml` përcakton versionin e Python-it (3.12) dhe paketat PyKEP, NumPy e Matplotlib.

   ```text
   conda env create -f environment.yml
   conda activate keplerian-tsp
   ```

2. Kontrollo që në dosjen `esa/` të jetë skedari `kttsp.py`. Nëse mungon, merre nga dega ku është ruajtur moduli referues i ESA-s.

   ```text
   git fetch origin add-esa-reference-validator
   git restore --source=FETCH_HEAD --worktree -- esa/kttsp.py
   ```

3. Provo fillimisht grupin e vogël të të dhënave.

   ```text
   python main.py small --iteracione 0
   ```

## Çfarë përmban projekti

Programi mund të ekzekutohet me tri grupe të dhënash. Ato dallojnë nga numri i objektivave dhe kufizimet e transferimeve.

| Emri në komandë | Skedari | Numri i objektivave |
| --- | --- | ---: |
| `small` | `data/easy.kttsp` | 49 |
| `medium` | `data/medium.kttsp` | 181 |
| `large` | `data/hard.kttsp` | 1051 |

Në komandë, `small`, `medium` ose `large` zgjedh grupin e të dhënave. Mund të përdorësh edhe `all` për t’i ekzekutuar të tre me radhë.

```text
python main.py medium --iteracione 0
python main.py large --iteracione 0
python main.py all --iteracione 0
```

`--iteracione` tregon sa prova 2-opt të bëjë programi për secilin grup. Me `0`, programi kontrollon vetëm rrugën fillestare. Për të provuar përmirësimin e rrugës, përdor për shembull `python main.py small --iteracione 32`. Nëse ekzekuton vetëm `python main.py`, programi përdor `small` dhe 32 prova.

## Si gjendet rruga

1. Programi lexon të dhënat e orbitave nga skedari `.kttsp`.
2. Me PyKEP llogarit transferimet e Lambert-it për të gjetur delta-v për kohët e provuara të nisjes dhe fluturimit.
3. Algoritmi *greedy* ndërton rrugën fillestare duke zgjedhur hap pas hapi një transferim që lejohet nga kufizimet.
4. Metoda 2-opt provon të kthejë rendin e disa objektivave radhazi dhe rillogarit transferimet. Programi e pranon ndryshimin kur rruga e re është e vlefshme dhe përfundon më herët.

## Struktura e projektit

- `main.py` nis programin, lexon argumentet dhe ruan rezultatet.
- `data/` përmban tri grupet e të dhënave. `data_loader.py` hap skedarin që i përket grupit të zgjedhur.
- `esa/kttsp.py` lexon formatin e të dhënave të ESA-s dhe kontrollon kufizimet e sfidës.
- `transfer.py` llogarit transferimet dhe delta-v.
- `algorithm.py` ndërton rrugën fillestare me *greedy*.
- `optimization.py` provon përmirësime me 2-opt.
- `validation.py` kontrollon rrugën dhe përgatit vektorin e vendimit në formatin e ESA-s.
- `visualization.py` krijon grafikun e trajektores.

## Si ruhen rezultatet

Programi shfaq në terminal numrin e objektivave të vizituar dhe statusin `VALID` ose `INVALID`. `VALID` do të thotë se rruga i plotëson kontrollet për vizitat, kohën dhe delta-v. Kur shfaqet `INVALID`, programi tregon edhe arsyen.

Në ekzekutimet me `--iteracione 0`, të tria rrugët dolën `VALID`. Programi vizitoi 49 nga 49 objektivat te `small`, 181 nga 181 te `medium` dhe 1051 nga 1051 te `large`.

Pas ekzekutimit, rezultatet ruhen në dosjen `results/`. Për shembull, për `small` krijohen këta skedarë.

- `results/small.json` ruan rendin e vizitave, kohët e transferimeve dhe delta-v në metra për sekondë. Kur rruga është e vlefshme, ruan edhe vektorin e vendimit për ESA-n.
- `results/small.png` tregon rrugën fillestare dhe atë përfundimtare. Grafiku krijohet kur rruga përfundimtare është e vlefshme.


## Burimet

Sfida, të dhënat dhe moduli referues janë publikuar nga Agjencia Evropiane e Hapësirës (ESA). [Faqja e sfidës](https://optimize.esa.int/challenge/spoc-4-keplerian-tomato-traveling-salesperson/p/large) · [Kodi referues i ESA-s](https://api.optimize.esa.int/media/problems/spoc-4-keplerian-tomato-traveling-salesperson-large-1775056320972.py)
