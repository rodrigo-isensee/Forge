---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r11-lista-so-diminui
commit: 93ee1073bc3c4d2b93706b42eae845e55aae9b51
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3164, PR 1630, R11 do G2)

Etapa E1.3164, feita por instância que não é a autora (a autora foi a E1.3161). Base `1d6dff5bb515`, head revisado `93ee1073bc3c`. Classe C (`forge-check pr`: protegido da catraca `tests/catraca.py`).

## Escopo lido
- `tests/catraca.py`: `LISTA_FECHADA`, `lista_fechada_em`, `regra_lista_so_diminui` e a chamada em `_violacoes_das_regras` (+43 linhas de código, dentro do teto H1, um comportamento só).
- `tests/test_catraca.py`: classe `ListaFechadaSoDiminui`, 12 testes `test_e3_*`.
- `tests/mutantes/v049-g2-r11-lista-so-diminui.json` (8 mutantes) e `-2.json` (3), `changelog.d/v049-g2-r11-lista-so-diminui.md`.

## Conferência
1. Faz o que a seção 3 de `docs/security/ameacas/v049-g2-parecer-status-v0.md` pede (linhas 78-79): passa só com L_b ausente, ou com L_b, L_m e L_h em 100644, na forma, e L_m, L_h contidas em L_b. A base é a `base_efetiva` (no CI, o `HEAD^1`), L_h vem de `ponta_promovida`. Nem mais nem menos; R5 a R9, R12 e R13 intocados.
2. Falha fechada: o `ErroDeGit` do `ls-tree` e do `cat-file` sobe até `violacoes_das_regras` (`FALHAS_DO_GIT`) e vira violação de git, com `NAO_LIBERAVEL`. `UnicodeDecodeError` e `json.JSONDecodeError` são `ValueError` e caem em "fora da forma". A forma é igual à do leitor `bin/forge_pareceres.py:419`, então os dois não divergem.
3. Sem liberação pelo rótulo: a mensagem leva `NAO_LIBERAVEL`, que `main` põe em `custo` (`tests/catraca.py:2788`), e `sem_os_dispensados` só retira `msg_protegido` do dia a dia. `test_e3_rotulo_nao_cala` prova os dois caminhos, com ambiente limpo (AR-4).
4. Lista positiva (AR-3, AR-15): só a combinação aceita devolve `[]`, e todo o resto reprova.
5. Testes: os 12 cobrem L1 a L11 (cresce, vazia que cresce, apaga, apaga e recria, renomeia, link, pasta, submódulo, 100755, forma, falha do `cat-file`, base fora da forma, merge com os dois lados) e os casos que passam (criação, reordenada com repetidos, diminui).
6. Commits: três, em Conventional Commits em português, com a etapa citada.

## Mutantes (as duas specs)
- Local, `bin/forge-mutante --processos 1` com as duas specs no `93ee1073bc3c`: 11 de 11 mortos (rc=0).
- CI: `mutação (specs do diff)` verde nas duas specs.
- **Quatro mutantes morrem por erro, não por asserção.** São o da lista ausente (`tests/catraca.py:1355`), o da forma sem `isinstance(numeros, list)` (`:1363`, na `-2.json`) e os dois do `is not None` de L_m e L_h (`:1377`, na `-2.json`). Levantam `TypeError`: `None[0]`, `iter(float)` e `None <= frozenset`.
  - **Lista ausente e os dois `is not None`: basta.** No da lista ausente, o teste espera `[]` e recebe exceção, o que é diferença real (a criação da lista quebraria a catraca). Nos dois do `is not None`, com L_m ou L_h ausente a comparação `None <= frozenset` sempre levanta: nenhuma entrada passa indevidamente sob o mutante. O `TypeError` não é pego por `violacoes_das_regras` (só `FALHAS_DO_GIT`), então a catraca cai, o que é fechado. O único efeito do mutante é trocar a mensagem por um traceback, e o teste distingue os dois.
  - **Forma sem `isinstance` (`:1363`): não basta sozinho.** Sob ele, `{}` e `""` passam no R11, porque `all()` de vazio vale `True` e `frozenset` dá vazio. Sondei isso numa cópia mutada: o subteste com `head=b'{}'` e `head=b'""'` falha por asserção, e só sobra a violação liberável do PROTEGIDOS. O teste atual o mata só pelo `TypeError` de `1e3`/`NaN`, sem a entrada que o mutante deixa passar (A1). O código está certo e o leitor também recusa `{}`, por isso fica como recomendado.

## Achados
- A1 (recomendado) tests/test_catraca.py:6132 · o mutante sem isinstance(list) da guarda catraca.py:1363 morre só por TypeError de 1e3/NaN; sob ele {} e "" passam no R11 (sondado em cópia mutada). Acrescente b'{}' e b'""' a `ruins` para matá-lo por asserção.
- A2 (recomendado) tests/catraca.py:1377 · o L_h ⊆ L_b (pedido na linha 79 da ameaça) reprova sem rótulo todo PR empurrado depois de uma drenagem sem trazer a develop; o critério de reversão do PR cobre só criar/encolher. Cite esse caso no critério ou no `Corrigir:` da mensagem.

## Parecer
Aprovado. O R11 faz o que a seção 3 da ameaça pede, cai fechado em erro de git e de forma, o rótulo do dono não o cala, e os 11 mutantes morrem (local e CI). Os dois achados são recomendados e viram cartão depois do merge. A1 reforça o teste da guarda da forma, sem defeito no código. A2 é o custo operacional do L_h, que a segurança decidiu.

- ci: 93ee1073bc3c4d2b93706b42eae845e55aae9b51 verde
run 50703614021 (CI), 50703614049 (Catraca); o descendente 35bf365 (só o parecer de segurança) também verde no run 50705707022, fora `bateria` e `catraca` exigidos.
