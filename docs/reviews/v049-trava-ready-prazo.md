---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-trava-ready-prazo
commit: 48f0457635350e050282fb44f2cfbc8b21bfbf6d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (TRAVA-PR-READY-PRAZO-3S; E1.1174, PR 1362)

- ci: 48f0457635350e050282fb44f2cfbc8b21bfbf6d verde

## Escopo lido
Diff `572c8ee3..48f04576` (2 commits): `hooks/parecer.py` (o conjunto `COMANDOS_DO_PRAZO_LONGO` e a guarda do `MERGE_DE_PR.search`), `hooks/_comum.py` (1 linha de comentário), `tests/test_trava_ready_prazo.py`, `tests/apoio_volta_unica.py` (medida do corpus), `tests/provas/v0479-corpus-custo.md`, `bin/forge-testes` (mapa `FORGE_CHECK`), `tests/mutantes/v049-trava-ready-prazo.json`, `tests/mutantes/v0456-e4a.json` (realinhado) e o fragmento `changelog.d/v049-trava-ready-prazo.md`. Classe C (controle do Forge). Código: 6 linhas em `hooks/parecer.py`, um comportamento, dentro do teto (H1).

## Verificações
- **Nada recusado por conteúdo passa.** O diff não toca a decisão: `pronto_de_pr` e `verificar` (com `ATALHO`) seguem iguais; só o `MERGE_DE_PR.search` passa a casar também `gh pr ready` como palavras de um comando. O `estender_prazo` (`hooks/_comum.py:3041`) só troca o prazo para `PRAZO_DO_MERGE_S` e nunca o encurta nem libera. Os ataques 2 (reprovado gravado e sem resultado nem parecer) e 4 (aprovado de outro head ou de outro escritor) rodam o `verificar` de verdade sob o relógio falso e recusam com `R-REVIEW`.
- **Prazo vencido segue recusando.** Ataque 3: decisão em 7,5 s (no limite) e em 8,5 s recusa com `o hook não decidiu em 7.5 s a chamada com ação crítica`. O ataque 1 confere a sequência do vigia (`[3.0, 7.5, 0]`), o que prova o rearme e o desarme.
- **Só o comando ganha o prazo.** `ready` como argumento (`gh pr create --title ready`) ou em corpo de heredoc devolve `None`, a mesma leitura por palavras do merge (A1 da segurança da 0.45.5). `gh -R dono/repo pr ready` fica com os 3 s: na dúvida, menos tempo, como o merge hoje.
- **Mutantes.** Guardas mudadas: a linha do `if any(...)` (`hooks/parecer.py:68`, M1 e E4A-3/E4A-5 realinhados) e o conjunto (`hooks/parecer.py:52`, M2): um mutante por linha. A spec antiga `v0456-e4a.json` foi realinhada ao texto novo (AR-12 evitado); nenhuma outra spec cita a comparação antiga (grep em `tests/mutantes/`). O `bin/forge-mutante tests/mutantes/v049-trava-ready-prazo.json --processos 1` foi recusado pela carga no review ("load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado"); não rodei à mão. Fica a medida do autor no corpo do PR (M1, M2, E4A-3, E4A-4, E4A-5 mortos), que ele reroda no mesmo head.
- **Teste do item:** `python3 -m unittest -v tests.test_trava_ready_prazo` no head: 5 testes, OK (0,35 s). O teste limpa o ambiente (`sem_manutencao`, `clear=True`, sem `FORGE_GUARDA_ABERTA`) e não depende de hora nem de sono real.
- **Custo do corpus.** +812 passos (7172023 -> 7172835), +0,317% sobre 7150166, dentro da alçada de +0,5% dos hooks; subprocessos iguais (6816). A conta bate com a medida do CI (7173295 - 460 = 7172835) registrada em `tests/provas/v0479-corpus-custo.md`.
- **Afrouxa regra?** Não: a trava decide o mesmo e só deixa de recusar por lentidão entre 3 e 7,5 s, a mesma folga de parede medida no #888 para o merge. Nada sai de `docs/regras/` nem de `tests/config.json`. O PR traz critério de reversão.
- **CI:** run 48313342356 (bateria) e 48313474295 (catraca) no head 48f04576, todos os checks concluídos verdes, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo do dono.
- **Commits:** dois, Conventional Commits em português, o fragmento de changelog no primeiro.

## Achados
- A1 (recomendado) tests/test_pr_hook_rapido.py:1 · a docstring ainda diz que o `gh pr ready` decide em 3 s; agora o prazo dele é o longo (7,5 s), como o merge. Limite antigo no texto (classe do AR-9): atualizar a frase.
- A2 (recomendado) bin/forge-testes:171 · falta o espaço depois da vírgula em `"test_trava_ready_prazo","test_atualizar_tolera_correcao"`; o resto da tupla usa `, `.

## Parecer
Aprovado. A mudança dá ao `gh pr ready` o prazo que o merge já tinha, pela mesma leitura por palavras, sem tocar a decisão: os quatro ataques provam que reprovado, faltando, outro head e escrito fora da ferramenta seguem recusados, e que o prazo longo vencido recusa. A1 e A2 são recomendados e viram cartão depois do merge.
