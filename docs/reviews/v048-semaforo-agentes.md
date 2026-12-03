---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-agentes
commit: 84e18d4f277a8a037bcfc4ef7009731269d6c755
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v048 (E14.1479), O7-SEMAFORO-PESADO no forge-testes e no forge-mutante, PR 1143

Revalidação (H3, `R-REVIEW`) no head 84e18d4f, só o delta desde o parecer anterior (reprovado por A1 no head 8aa3f0a7). A 1.ª rodada (E14.1452) leu o PR inteiro; o que ela aprovou fora do delta não foi relido.

- ci: 84e18d4f277a8a037bcfc4ef7009731269d6c755 verde
- delta lido (`forge-check parecer delta`, 8aa3f0a7..84e18d4f): `hooks/pesado.py`, `tests/mutantes/v048-semaforo-agentes.json`, `tests/test_semaforo_rodada.py` (commits 5dc25ac3, 58ab54d9, 84e18d4f).
- testes do item: `python3 -m unittest tests.test_semaforo_rodada` na cópia do head: 12 testes, OK (9,3 s); o teste da S1 roda sem skip.
- mutantes declarados: `bin/forge-mutante tests/mutantes/v048-semaforo-agentes.json`: SR-M1 a SR-M14 morreram (rev 84e18d4f277a).
- cobertura das guardas do delta: `bin/forge-mutante --cobertura --base 5c701c5a`: `hooks/pesado.py:257`, `:259`, `:432` e `:513` cobertas (SR-M11, SR-M13, SR-M12, SR-M8); o SR-M14 cobre o `RODADA` de `:510`.
- valor esperado em `tests/test_testes_tocados.py` (306d241e, da 1.ª rodada): os três trocados seguem o mapa de `bin/forge-testes:225` (`bin/forge-mutante` → `test_semaforo_rodada`); o teste acompanha a fonte, não afrouxa.
- tamanho (H1): 21 linhas de código no delta (o `e_ancestral`, a guarda e o `RODADA`), um comportamento.
- segurança e QA revisam em paralelo; valem os pareceres deles, não refeitos aqui.

## Achados
- A2 (recomendado) bin/forge-mutante:1233 · O hook roda com `cwd=raiz` (a pasta do script), não a do chamador: num projeto, o forge-mutante do PATH vem do cache do plugin, sem git, e a vez nunca é pedida (S2 da 1.ª rodada); já nas ideias.
- A3 (recomendado) bin/forge-testes:1322 · `esperar_a_vez` é cópia literal da de `bin/forge-mutante:1224`; o lugar dela é o `bin/forge_apoio_testes.py`, com um teste só; já nas ideias.
- A4 (recomendado) hooks/pesado.py:507 · O evento da rodada finge `.githooks/pre-push --suite`: a vez gravada e o aviso de quem espera mostram esse comando, não o que a pediu; já nas ideias.

## Sondas

## Parecer
Aprovado. O A1 está corrigido como sugerido: no `--rodada`, a vez viva cujo pid é ancestral do processo (`e_ancestral`, cadeia de pais pelo `/proc`, até 64 passos, parando no init e falhando fechado se o `/proc` não se lê) é da sessão que lançou o comando, e o hook sai sem esperar e sem gravar; a vez segue com o PreToolUse que a pegou, e o PostToolUse dele a solta. A guarda vem antes do ramo do PostToolUse e só vale com `RODADA`, então o hook de sessão não muda. O sandbox fica fora do caminho porque o `evento_da_rodada` já devolve None com a pasta da máquina só leitura.

Testes: `test_ancestral_segue_os_pais_do_proc` prova a cadeia (ancestral direto e distante, pid de fora e o corte no init, que mata o SR-M13); `test_rodada_sob_a_vez_da_sessao_que_a_lancou_nao_espera` refaz a S1 em subprocesso limpo (`-I`, ambiente do teste), com controle: o mesmo `--rodada` de outra sessão espera o teto. Nesse teste a cadeia e a vida do pid vêm injetadas, o que basta porque a parte real do `e_ancestral` tem teste próprio. O SR-M8 foi reescrito para a nova forma do `if RODADA:` e segue único na fonte.

A2 a A4 não bloqueiam e já estão nas ideias; a S2 segue sem teste gravado porque depende do A2.
