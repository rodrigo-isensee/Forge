---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-em-uso-fica
commit: 7399bb63b548dcdda9c7bf57880ce5795bcc3b1c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-27
---
# QA: v049, a limpeza não apaga a cópia em uso (PR 1836, E1.4167)

- ci: 7399bb63b548dcdda9c7bf57880ce5795bcc3b1c verde

Aprovado: o processo com cwd, root ou arquivo aberto na cópia a segura em todo modo do `--apagar`, a cópia sem uso sai e a leitura negada não solta nada. Fica um baixo (A1): "programa vivo que usa a cópia" é mais largo do que o conferido.

afrouxamento real: não. A conferência passou do `--entregues` para todos os modos, roda antes e depois do rename e na sobra do `.lixo/`, e o que antes contava como livre (leitura negada, segundo nome do arquivo) agora segura. O `tests/proc_legivel.py` troca a negação da máquina só nos testes; a negação tem teste com erro fingido e foi vista aqui com processo de verdade.

## Plano e resultado

Critérios do objetivo do brief e do cartão (E1.4118). Cenários em pasta descartável, com processo de verdade.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: cópia com programa dentro fica | cwd dentro; fd aberto com cwd fora; script de shell aberto; `git cat-file` vivo (suíte) | cwd, fd, `--apagar` e `--enviadas` | passa; a linha `fica` diz o processo |
| CA-2: cópia sem uso sai | segunda cópia livre em cada cenário | n/a | passa |
| CA-3: sem ler os processos, nada sai e a mensagem explica | `/proc` real do sandbox, com e sem processo dentro | leitura negada | passa: 0 apagadas e 2 ficam, `não sei se está aberto ([Errno 13] Permission denied: '/proc/1/cwd')` |
| CA-4: quem entra no meio e a sobra do `.lixo/` | `test_quem_entra_depois_da_primeira_conferencia_segura`, `test_sobra_do_lixo_em_uso_espera` | entre as conferências | passa |
| CA-5: programa vivo cujo binário ou script já fechado está na cópia | cwd fora, binário e script versionados na cópia | exe e arquivo fechado | não segura (A1) |

Nos cenários de CA-1, CA-2 e CA-5 o `/proc` é o de `tests/proc_legivel.py`, porque no sandbox a negação real impede qualquer remoção.

Saída de CA-5 (o processo seguia vivo na hora da medida):

```
binario vivo: True exe: <cópia>/dorme cwd: / em_uso: None
python vivo: True exe: /usr/bin/python3.14 cwd: / em_uso: None
apagada 'c1': o item de 'melhoria/x' acabou; limpa e com tudo na origem
```

## Testes

`python3 -m unittest tests.test_forge_copia_em_uso tests.test_forge_copia_varrer`: `Ran 144 tests in 519.070s`, `OK`. A suíte e a mutação são as do CI: no head, as 10 partes e as seis specs de `mutação (specs do diff)` passaram.

Vermelho (`bin/forge-testes --vermelho e83d54cd --modulos test_forge_copia_em_uso`):

```
vermelho: base=e83d54cd57ab head=7399bb63b548 módulos=test_forge_copia_em_uso (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-em-uso-fica.md, tests/proc_legivel.py
contagem: prova (API ausente)=9
```

Como o auxiliar dos testes também volta à base, repeti num clone descartável revertendo só o `bin/forge-copia`: `Ran 9 tests`, `FAILED (failures=10)` (contam os subtestes), com o programa antigo apagando a cópia do `git` vivo, a de leitura negada e a sobra em uso. O teste do processo que some passa na base, como o corpo do PR declara.

Mutantes, a lista contra o diff (`bin/forge-mutante --cobertura --base e83d54cd`, rc=0): toda linha de guarda mudada saiu `coberta` ou `isenta` com motivo; nenhuma sem mutante. Os mutantes antigos realinhados seguem sobre a mesma guarda.

## Cópias reais

Só `varrer --seco`, com o programa do head: rc=0, `73 sairiam e 87 ficam`, `nada apagado`, cerca de 8 min com a máquina carregada. O `--seco` não faz a conferência nova, então não mede quantas dessas o `--apagar` seguraria.

## Não verificado

- O `--apagar` em cópias reais e o tempo da conferência nelas.
- A remoção com processo livre sob o `/proc` sem troca (exige máquina em que nada negue a leitura).

## Achados

- A1 (recomendado) bin/forge-copia:1716 · reproduzido: binário ou script da cópia rodando com cwd fora não a segura e o --apagar a solta. Somar "exe" a cwd e root cobre o binário; o script fechado não aparece como aberto. O corpo do PR só cita o mapeado em memória.
