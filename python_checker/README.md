# CTL Model Checker — Version Python

Implémentation complète de la partie 2 du TP en Python, avec :
- lecture de modèle de Kripke
- parser CTL
- labeling CTL avec points fixes
- contre-exemples simples
- campagne de tests sur 3 modèles (dont celui de la partie 1)

## Structure

- `kripke.py` : structure du modèle
- `model_loader.py` : lecture du format texte Kripke
- `formula.py` : AST des formules CTL
- `parser.py` : parseur CTL
- `model_checker.py` : `label(M, φ)` + points fixes
- `counterexample.py` : génération de chemins témoins
- `cli.py` : exécution formule par formule
- `tests/run_tests.py` : campagne de tests
- `models/` : 3 modèles de test

## Grammaire CTL supportée (directive modifiée)


```text
φ ::= true | false | p | ¬φ | φ ∧ φ | φ ∨ φ | φ ⇒ φ
| EX φ | AX φ | EF φ | AF φ
| EG φ | AG φ
| E[φ U φ] | A[φ U φ]
```

Priorité implémentée :

```text
¬ > ∧ > ∨ > ⇒ > opérateurs temporels
```

## Format modèle Kripke

Lignes supportées :

- `AP p q r`
- `state s0 init p q`
- `state s1 q`
- `trans s0 s1`

Contraintes :
- exactement un état initial (`init`)
- AP utilisées dans les états doivent être déclarées

## Exécution d'une formule

Depuis le dossier `python_checker` :

```bash
python3 cli.py models/part1_mutex.kripke "AG !error"
python3 cli.py models/part1_mutex.kripke "EF critical"
python3 cli.py models/liveness_cycle.kripke "AG EF done"
```

Sortie :
- ensemble des états satisfaisants
- verdict sur l'état initial
- nombre d'itérations de points fixes
- temps d'exécution
- contre-exemple quand pertinent

## Lancer les tests (2–3 modèles demandés)

Depuis `python_checker` :

```bash
python3 tests/run_tests.py
```


Le script exécute 6–8 formules par modèle sur :
- `models/part1_mutex.kripke` (modèle partie 1)
- `models/liveness_cycle.kripke`
- `models/safety_deadlock.kripke`

Mesures affichées :
- verdict état initial
- taille de l'ensemble satisfaisant
- itérations de points fixes
- temps en millisecondes
