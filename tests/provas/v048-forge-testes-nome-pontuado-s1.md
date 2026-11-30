# Prova: sonda S1 do review, custo do plano (v048 E14.545)

Sonda S1 do review 0ada208 (A1): cópia com 1 commit que só acrescenta '# sonda' a tests/test_pesos_teto.py; 'forge-testes --listar --base HEAD~1' com o bin da base e do head, 3 vezes cada.

Máquina do autor: 12 núcleos, Python 3.12.3. A cópia é um `git clone --shared` do head 08d845e9a com o commit da sonda
por cima; cada bin roda com `python3 -I`, ambiente sem `GIT_*`, cronômetro `time.monotonic()` em volta do subprocesso.
Base é o merge-base da branch com a develop (5beee0a55, sem o `so_codigo`); o Base-sha do brief (62d6f42) não tem o
plano dirigido para o test_pesos_teto (sai `suíte completa (tests/test_pesos_teto.py sem mapa)`) e não serve de régua.

```
merge-base 5beee0a55 rc=0 0.85 0.87 0.75 s
head antes 0ada208   rc=0 2.74 2.19 1.98 s
head novo  08d845e   rc=0 0.53 0.53 0.56 s
md5 da saída, os três: 3ad892d5a1464a85fbf018f9c8c4baed (mesmo conjunto, 12 módulos)
```

O conjunto é o mesmo nos três; o head novo fica abaixo da base porque a busca no texto cru descarta antes quase todo
texto de tests/, e o `so_codigo` só tokeniza o que já casou (o test_hooks segue no plano pelo `varre`, o glob de tests/,
não pelo nome).
