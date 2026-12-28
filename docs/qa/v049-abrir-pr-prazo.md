---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-prazo
commit: 6d3e40f8aab29da62dfdba342e3126d789e0b115
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: PR 1913, prazo estourado da conferência de mutantes no forge-abrir-pr (v049 E1.4319)

Veredito: quando a conferência de mutantes estoura o prazo, sai um motivo legível, o código de saída é 1 e nenhum PR nasce.

Diff revisado (`9464fd2f4b..6d3e40f8aa`): `bin/forge-abrir-pr`, `tests/test_forge_abrir_pr_prazo.py`, `tests/mutantes/v049-abrir-pr-prazo.json` e `changelog.d/v049-abrir-pr-prazo.md`.

- ci: 6d3e40f8aab29da62dfdba342e3126d789e0b115 verde

Check-runs do mesmo sha: suíte em 10 partes, instalação, `mutação (specs do diff)` com `tests/mutantes/v049-abrir-pr-prazo.json`, verificações longas e catraca concluídos e verdes; os pulados são de push na develop ou informativos. Falta só o `bateria` que espera parecer.

afrouxamento real: não. Antes, o estouro terminava em traceback, com saída 1 e sem chamar o `gh`. Agora termina numa falta, com saída 1 e sem chamar o `gh`, e as outras conferências ainda rodam e somam faltas. O prazo continua em 300 s, sem opção nem variável de ambiente, e só `TimeoutExpired` é tratado. Nenhum caso recusado passa a abrir.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o estouro vira falta legível com o prazo, saída 1 | CT-01, CT-02, E-01 | estouro mudo | passou |
| CA-2: nada é criado | CT-01, CT-05, E-01 a E-05 | saída parcial que parece aprovação | passou; `gh` falso sem chamada |
| CA-3: a saída parcial não é lida nem mostrada | CT-04, CT-06, E-02, E-03 | caractere cortado e de controle | passou |
| CA-4: processo que sobra não vira aprovação nem prende o comando | CT-05, E-04, E-05 | filho sai com 0 e neto segura a saída | passou |
| CA-5: as outras conferências seguem e aparecem juntas | CT-02 | mais de uma falta | passou |
| CA-6: outro erro na chamada não conta como conferência feita | CT-07 | `OSError` | passou |
| CA-7: a ajuda avisa que a abertura pode passar de 120 s e pede 600 s | CT-08 | `n/a` | passou |
| CA-8: sem estouro, o PR segue abrindo em rascunho | CT-09, E-00 | conferência verde | passou |

CT-01 a CT-08 são os `test_t1` a `test_t8` de `tests/test_forge_abrir_pr_prazo.py`; CT-09 é o `test_conferencia_que_termina_abre_o_pr`. E-00 a E-05 são os ensaios abaixo.

## Cenários e resultado real

Só o módulo novo rodou aqui; a suíte e a mutação são as do CI.

```
$ python3 -m unittest tests.test_forge_abrir_pr_prazo -v
Ran 9 tests in 6.272s
OK
```

Vermelho antes do verde:

```
$ bin/forge-testes --vermelho 9464fd2f4bad9b957eb3ab1fe9976024ccbbd4c2 --modulos test_forge_abrir_pr_prazo
vermelho: base=9464fd2f4bad head=6d3e40f8aab2 módulos=test_forge_abrir_pr_prazo (restrito por --modulos)
revertidos à base: bin/forge-abrir-pr, changelog.d/v049-abrir-pr-prazo.md
contagem: não prova (passa na base)=2; prova (asserção)=1; prova (exceção)=6
```

Os dois que passam na base são o controle (CT-09) e o de outro erro (CT-07), como o PR declara.

Mutantes: a lista foi conferida contra o diff; cada linha de guarda mudada tem mutante (a constante do prazo, o tratamento do estouro, o retorno, o `timeout=` e o `epilog`).

```
$ bin/forge-mutante --cobertura --base 9464fd2f4bad9b957eb3ab1fe9976024ccbbd4c2
rc=0
$ bin/forge-mutante --conferir --base 9464fd2f4bad9b957eb3ab1fe9976024ccbbd4c2 --rev HEAD
conferidas: o trecho de cada spec do diff está no lugar
rc=0
```

Ensaio em cópia descartável, fora dos testes do autor: o comando inteiro em processo próprio, origin local, `gh` falso, `forge-mutante` falso só quando executado como programa e prazo baixado para 2 s na cópia. A base e o head receberam o mesmo arranjo.

| Ensaio | Base | Head |
|---|---|---|
| E-00: conferência que termina | saída 0, `gh` 1 vez | saída 0, `gh` 1 vez |
| E-01: estouro mudo | traceback, saída 1 | só a falta do prazo, saída 1, 2,6 s |
| E-02: saída parcial que parece aprovação | traceback, saída 1 | só a falta do prazo, saída 1 |
| E-03: caractere cortado e de controle | traceback, saída 1 | só a falta do prazo, saída 1 |
| E-04: filho sai com 0 e neto segura a saída | traceback, saída 1 | só a falta do prazo, saída 1 |
| E-05: filho preso e neto segura a saída | traceback, saída 1 | só a falta do prazo, saída 1 |

Em E-01 a E-05 o `gh` falso não foi chamado, nos dois lados.

Processo que sobra: em E-04 e E-05 o neto continua vivo depois que o comando termina, na base e no head. O diff não muda isso (só o filho direto é morto); os netos do ensaio foram encerrados pelo PID.

## Não verificado
- Estouro real de 300 s com o `forge-mutante` verdadeiro: não reproduzido; o ensaio usa prazo de 2 s.
- Log do job de mutação: não lido; vale a conclusão do check-run.
- A etapa E1.4319 pede até 150 linhas: o diff soma 200 inserções, a maior parte teste, mutantes e fragmento. Não foi tratado como defeito.
