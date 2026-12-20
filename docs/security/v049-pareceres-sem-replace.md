---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-sem-replace
commit: fdbb8c5e7d3841235c0acc6ad0721a25821ba473
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049 (PR 1597, lista fechada sem git replace)

Primeira rodada (E1.2890), diff inteiro contra a `develop` (Base-sha 8a6f732dfc480ec27b1bfa50430caa5ac67e3e87): 1 commit, 5 arquivos (`bin/forge_pareceres.py`, o teste, duas specs de mutante e o fragmento do changelog). `bin/forge-check` não muda; os chamadores de `lista_fechada` (`bin/forge-check:2442`, `:5039`) seguem iguais.

Gatilhos: leitura da lista fechada dos pareceres (M10.2 do modelo `docs/security/ameacas/v049-g2-m10-2.md`), git lido na cópia do agente.

**Afrouxamento real: não.** O RQ1 tira o efeito do `git replace` em toda leitura do `git_lido`; o RQ3 troca dois casos que davam None (dormente) por Recusa. Nenhum caminho que antes recusava passa a aceitar.

## Achados

## Sondas

## Detalhe dos achados
Requisitos do modelo M10.2, conferidos no head fdbb8c5e:

- **RQ1 (A1, A2):** `--no-replace-objects` no começo de `SEM_CONFIG_DA_COPIA` (`bin/forge_pareceres.py:24`), então vale para `ls-remote`, `cat-file -e`, `ls-tree` e `cat-file blob`. Testes `test_replace_do_commit_remoto_nao_vale` e `test_replace_do_blob_da_lista_nao_vale` (`tests/test_forge_pareceres.py:1535`, `:1542`). Sonda minha (`python3 -I`, módulo do head) num repositório temporário: S1 e S2 do modelo agora dão `frozenset({947})`. Também dão `frozenset({947})` com `core.useReplaceRefs=true` na config da cópia, ou seja, a opção da linha de comando prevalece sobre a config.
- **RQ3 (A4):** None só com `ls-tree --full-tree` de rc 0 e saída vazia (`:407-408`). Uma entrada fora de `100644 blob <sha>\t<caminho>` (`:409-411`) dá Recusa, e o `cat-file` que falha depois de a entrada existir também (`:412-414`). Os testes cobrem pasta, ligação simbólica e executável (`:1558`), além do `ls-tree` e do `cat-file` falhos (`:1580`). Pela sonda, o caminho como submódulo (gitlink 160000) também dá Recusa.
- **RQ4 (A5):** a assinatura segue `lista_fechada(raiz)`, e o teste a prova por `inspect.signature` (`:1590`). Não entra variável de ambiente, opção nem parâmetro, e nenhum chamador muda. O `tem_commit(raiz, alvo)` novo (`:404-405`) devolve None só sem rede e sem o ref local, como antes, quando o `cat-file` falhava. Com rede, o alvo é o commit do `ls-remote`, já conferido em `:398-402`. **Nenhuma válvula reabre o ref local:** ele segue lido só sem rede, o que não muda (é o RQ2, que espera a D-2 do dono). Com rede, o ref local à frente com outra lista não vale: a sonda dá `frozenset({947})`, e o teste `test_ref_local_forjado_perde_para_o_remoto` segue verde. O teste do RQ4 simula a falha no `cat-file` e no `ls-tree`, e não a do `ls-remote` pedida no modelo. Ela depende do RQ2, que não entrou, então está coerente.
- **Corpus de legítimos:** com rede e sem o arquivo, None (sonda S8). A lista só no head não vale. Os 19 testes de `ListaFechada` passam localmente.
- **Mutantes (PA-7, AR-1):** `tests/mutantes/v049-pareceres-sem-replace.json` cobre tirar o `--no-replace-objects`, a checagem do `ls-tree` (rc e saída vazia), o regex da entrada e o Recusa do `cat-file`. O CI dá `mutação (specs do diff)` verde para ela e para `v0481-f1p2-c2b.json`, ajustada às linhas novas. Localmente o `forge-mutante` não rodou: carga da máquina acima do teto.
- **Fora do L2, cartão ao dono de cada arquivo (já previsto no modelo):** `hooks/conformidade.py:3145` (a `lista_fechada` do hook) e `bin/forge-fechar:2782` (`git cat-file -e` sem `--no-replace-objects`) seguem expostos ao `git replace`.

CI do head fdbb8c5e: todos os jobs concluídos e verdes (suíte 10/10, instalação, mutação, catraca e bateria). Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git local, sondas em repositório temporário (`python3 -I`) e unittest. `forge-mutante` não rodou localmente por carga da máquina; vale o job de mutação do CI.
