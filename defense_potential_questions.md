# TFG Defense Q&A Notes

## Q1

> **Why compare a commercial solver like Gurobi against open-source solvers (HiGHS, SCIP)?**

### My Answer:

"Well, that’s a good question.

Thing is that this implementation will be made public for anyone, and if public or private organisations want to use it, they will have no obstacles. Remember that Gurobi is private software with enterprise licenses only for organisations, and some of them don't have the money for a license.

What I aim is for organisations to get a meaningful insight on the different solvers and to understand they can start working with open source software, and for other companies and organisations it would serve as a valuable resource to assess whether Gurobi fits their needs."

---

## Q2

> **Why use SAMUR-Protección Civil data to calibrate parameters for SUMMA 112?**

### My Answer:

"SUMMA 112 does not disclose data about its interventions farther than figures. On the other hand, SAMUR discloses district, duration, reason and outcome.

Since I needed empirical data to determine the parameters to be used in MEXCLP, I figured out SAMUR was the right choice as the geographical area it is operating at is actually within the covered by SUMMA 112 — Madrid City is a subset of the 100+ municipalities SUMMA 112 serves — and population is just as half as the total population of CAM, SUMMA-covered area.

Using data from Madrid for sampling and estimation is a much better option than using academic statistics in this case."

---

## Q3

> **Follow-up — Isn't SAMUR strictly urban (Madrid City), whereas SUMMA 112 also covers suburban and rural areas?**

### My Answer:

"That is precisely why we do not treat the calibrated busy fraction $q$ as a single fixed constant, but rather use it as our empirical baseline and run a sensitivity analysis across a range of $q$ values to account for differences between dense urban cores and lower-density suburban or rural areas.

On top of that, this project only has assessed the coverage in 32 municipalities within Madrid metro area, with very similar population density and directly connected with the capital by major roads, Metro and rail services.

Rural areas, especially in the mountainous regions north and west of the autonomous community, are usually served by helicopters as distances to hospitals are much longer, thus falling into a different scope."

---

## Q4

> **«¿Qué aporta exactamente MEXCLP frente a MCLP y CMCLP en un caso real como el SUMMA 112? ¿No bastaba con un modelo determinista con capacidad?»**

---

## Q5

> **«Has calculado la matriz de tiempos con OSRM sobre red viaria estática. En Madrid los atascos en la M-30, M-40 o A-5 cambian radicalmente los tiempos según la hora; ¿cómo afecta eso a tus resultados?»**

---

## Q6

> **«Al agregar la demanda en los centroides de las secciones censales y recortar a 32 municipios, ¿no se produce un "efecto frontera" (edge effect) donde los barrios del borde parecen peor cubiertos o se ignora demanda/bases de municipios colindantes?»**

---

## Q7

> **«¿Tus modelos ubican ambulancias desde cero (greenfield) o parten de las bases actuales del SUMMA 112? ¿Es realista mover todas las bases de sitio?»**

---

## Q8

> **«Cuando aumentas el tamaño del problema o pasas a MEXCLP, ¿dónde empiezan a sufrir HiGHS y SCIP frente a Gurobi y por qué?»**

---

## Q9

> **«Si tuvieras 6 meses más, ¿qué sería lo siguiente que implementarías?»**
