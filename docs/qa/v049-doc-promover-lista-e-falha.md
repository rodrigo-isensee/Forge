---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-doc-promover-lista-e-falha
commit: 3a14495b6ed0308d5c07ee62e012830565794977
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049, PR 1474 (guia da promoção pela marca: PROTEGIDOS inteira e aviso da leitura que falha)

Classe T, só documentação e teste do guia (`R-QA`, passada única, 1.ª rodada: o diff inteiro de `ae04ec12` a `3a14495b`). Escopo testado: `docs/fechamento-integrador.md` (item "Promoção pela marca"), `tests/test_docs_metodo_merge.py`, specs `tests/mutantes/v049-doc-promover-lista-e-falha.json` (3 mutantes) e `tests/mutantes/v049-doc-aviso-promover-dryrun.json` (1 mutante realinhado), fragmento `changelog.d/`.

- ci: 3a14495b6ed0308d5c07ee62e012830565794977 verde

Os check-runs do head estão verdes no `gh pr checks 1474`, fora `bateria (espera parecer)` (pendente, espera este parecer; a `catraca` e a `catraca (conferência)` passaram).

## Critério → teste → resultado
O pedido não tem `CA-n`; a obrigação é a frase do guia bater com o código (E1.2088).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O guia diz que a lista do aviso de controle é a `PROTEGIDOS` inteira, não só `tests/catraca.py` (o código usa `a.startswith(c.PROTEGIDOS)`, tupla inteira) | `MetodoDeMergeNosGuias.test_promocao_pela_marca_diz_o_aviso_de_controle_do_dry_run` | a frase antiga (`catraca protege (tests/catraca.py)`) fica proibida por `assertNotIn` | passou; vermelho na base; o mutante da lista só no arquivo da catraca morre |
| O guia diz o aviso de quando a leitura do diff falha | o mesmo teste (`assertIn(FALHA_DA_LEITURA, item)`) | frase ausente | passou; o mutante sem o aviso da falha morre |
| A frase do guia é a que o `bin/forge-fechar` imprime | o mesmo teste (`assertIn("aviso: <frase>", bin/forge-fechar)`) | mensagem do script mudada sem o guia | passou; o mutante que muda a mensagem do script morre |
| O aviso de controle do `--dry-run` segue no guia (E1.2038) | o mesmo teste (a frase `toca caminho de controle que a catraca protege`) | frase removida | passou; o mutante da spec do dry-run morre |

## Provas

### Frase do guia contra a mensagem real
`bin/forge-fechar:2161` imprime `aviso: não consegui conferir se o diff toca caminho de controle da catraca (tests/catraca.py).`; o guia cita `não consegui conferir se o diff toca caminho de controle da catraca`, que é o começo exato dela (o complemento `(tests/catraca.py)` fica fora da citação do guia, e o teste confere o prefixo `aviso: ` mais a frase). A lista de `avisar_controle` é `c.PROTEGIDOS` inteira (`bin/forge-fechar:2159`), lida de `tests/catraca.py` conferido, como o guia diz; o erro de leitura do `git diff` sai por `sys.exit(1)` e o aviso não muda o código de saída (só `echo`), como o guia diz.

### Vermelho antes do verde (`bin/forge-testes --vermelho`)
```
vermelho: base=ae04ec128fea head=3a14495b6ed0 módulos=test_docs_metodo_merge (restrito por --modulos)
revertidos à base: changelog.d/v049-doc-promover-lista-e-falha.md, docs/fechamento-integrador.md
mantidos no HEAD: tests/mutantes/v049-doc-aviso-promover-dryrun.json, tests/mutantes/v049-doc-promover-lista-e-falha.json, tests/test_docs_metodo_merge.py
tests.test_docs_metodo_merge.MetodoDeMergeNosGuias.test_promocao_pela_marca_diz_o_aviso_de_controle_do_dry_run · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=3; prova (asserção)=1
```
Saída 0. O único teste mudado cai na base e passa no head; os outros 3 do módulo são herdados e passam dos dois lados (controles).

### Mutantes
`bin/forge-mutante` recusou a rodada em todas as 5 tentativas: `forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado` (semáforo do sandbox indisponível); isso é "sem veredito", não verde. Os 4 mutantes das duas specs foram então aplicados à mão, um por vez, com Python (`PYTHONDONTWRITEBYTECODE=1`), arquivo restaurado por escrita do conteúdo original, `git status` limpo no fim; cada `de` aparece 1 vez no arquivo e o controle (sem mutação) passa:
```
spec nova, guarda 1: ocorrencias_de= 1 controle_rc= 0 mutante_rc= 1 MORREU
spec nova, guarda 2: ocorrencias_de= 1 controle_rc= 0 mutante_rc= 1 MORREU
spec nova, guarda 3: ocorrencias_de= 1 controle_rc= 0 mutante_rc= 1 MORREU
spec do dry-run, guarda 1: ocorrencias_de= 1 controle_rc= 0 mutante_rc= 1 MORREU
```
O mutante realinhado da spec do dry-run usa o mesmo `de` que o guia tem hoje (1 ocorrência). Cobertura de linha de guarda: o diff não muda condição de código Python (só doc e teste); `bin/forge-mutante --cobertura --base ae04ec12` listou só `spec editada · tests/mutantes/v049-doc-aviso-promover-dryrun.json`, que é a spec realinhada.

### Anti-duplicação e módulo
`python3 -m unittest tests.test_forge.AntiDuplicacao`: `Ran 2 tests ... OK`. `python3 -m unittest tests.test_docs_metodo_merge`: `Ran 4 tests ... OK`. A suíte inteira vale pelo CI do mesmo sha (check-runs `suíte (python 3.12, parte 1/10 a 10/10)` e `teto de pulados` em `pass`), sem rerrodar local.

## Cenários e resultado real
- Caminho feliz: guia e script concordam na frase e na lista (conferido acima).
- Borda: frase do guia mais curta que a do script (sem o `(tests/catraca.py)`): é prefixo, o teste cobre o prefixo com o `aviso: `; mudança no script que quebrasse o prefixo derruba o teste (guarda 3 da spec nova).
- Erro e permissão: não se aplica (sem comportamento novo, sem código de produção alterado).
- Acessibilidade: não se aplica.

## Bugs
Nenhum aberto.
