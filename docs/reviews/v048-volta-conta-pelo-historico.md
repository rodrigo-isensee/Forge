---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-volta-conta-pelo-historico
commit: 6d9ccfa9962846e4bf301db51f03ce5bebcb51ac
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (melhoria/v048-volta-conta-pelo-historico, #1127, E14.1271)

Revalidação da volta 1 (H3). Li só o delta de `forge-check parecer delta docs/reviews/v048-volta-conta-pelo-historico.md`, intervalo `dbc64774..6d9ccfa9`, no domínio: `bin/forge-check` (`voltas_da_branch`, `corrigir_a_numeracao`, `gerar_volta`, `conferir_volta`), o fragmento em `changelog.d/`, as três specs em `tests/mutantes/`, `tests/test_brief_volta_selada.py` e `tests/test_volta_conta_pelo_historico.py`. O parecer anterior (`24b19918`) reprovou pelo A1.

## Verificação
- ci: 6d9ccfa9962846e4bf301db51f03ce5bebcb51ac verde
- `gh pr checks 1127` no head `6d9ccfa9`: todos `pass`, inclusive as 10 partes da suíte, a instalação e `bateria (espera parecer)`. Só aparecem como `skipping` os jobs de push na develop e a cobertura informativa. Nenhum check fica pendente.
- `bin/forge-mutante --conferir --base bbba7728`: "o trecho de cada spec do diff está no lugar".
- `bin/forge-mutante --cobertura --base dbc64774`: as linhas 5152, 5154, 5155 e 5169 estão cobertas (M1, M3, M5, M6, M7; M4 de v048-volta-selada; M19 de v0480-g1-1-uma-volta-3).
- Mutantes rodados no `6d9ccfa9` com 1 processo. Morreram M1 a M7 de v048-volta-conta-pelo-historico, M2, M4 e M6 de v048-volta-selada e M19 de v0480-g1-1-uma-volta-3.
- `python3 -m unittest tests.test_volta_conta_pelo_historico tests.test_brief_volta_selada`: 24 testes, OK.
- Tamanho (H1): cerca de 30 linhas de código no delta de `bin/forge-check`. Com a 1.ª rodada, o item segue dentro do teto.

## Pontos conferidos
- **A1 anterior (sobrescrita), resolvido.** `voltas_da_branch` agrupa os sha256 selados por nome. O arquivo presente cujo sha256 não está entre os selos do nome não é lido: soma 1 volta, entra em `sem_prova` e não vira sucessor, igual ao apagado. A sonda S1 virou `test_sobrescrita_com_qualquer_texto_conta_como_volta`: sai "volta 2", não "volta 1". A sobrescrita deixa de baixar a contagem.
- **Selado com sha diferente do selo.** Conta como volta sem ser lido, já que o `VOLTA_DE` só roda depois da prova do sha. Os testes cobrem o arquivo sem `Volta-de:`, o de 0 bytes e o link simbólico (`test_volta_sem_volta_de_ou_vazia_conta`, `test_volta_trocada_por_link_conta`). O M6 tira a comparação do sha e morre nos três testes.
- **A2 anterior (mensagem do selado sumido), resolvido.** Quando há selados sem prova, a "numeração contornada" da conferência traz `corrigir_a_numeracao(sem_prova)`. O texto diz quantos selados somaram, dá até 5 nomes (passados por `nome_seguro(sem_controle(...))`), avisa que podem ser de outro item e dá a saída: restaurar o conteúdo pelo sha da linha `brief selado` ou, sem o original, levar ao dono. A sonda S2 virou `test_selado_de_outro_item_apagado_diz_a_saida`. O controle `test_selado_de_outro_item_restaurado_sai_do_impasse` mostra que a restauração tira o impasse, e `test_numeracao_a_mao_sem_selado_sumido_manda_gerar` mostra que o Corrigir antigo continua quando nada sumiu. O M7 morre.
- **Ajustes de `test_volta_selada_editada_segue_contando` e `test_selo_com_outro_sha_nao_vale` ("já tem volta" → "volta 2").** O motivo do autor está no comentário dos testes e no commit (E14.1265): o selado com sha fora do selo agora é tratado como o apagado, sem ser lido, e por isso deixa de ser sucessor do anterior. Aceito. O que esses testes guardam (R-QA, segurança S1 do #1013) é que a edição não zera a contagem, e "volta 2" continua provando isso, com `assertNotIn("volta 1")` no primeiro. A troca de "recusa" por "volta seguinte numerada" é a mesma do apagado, que a 1.ª rodada já tinha aceitado. Não afrouxa nada: a contagem e a restrição da terceira volta continuam valendo.
- **M5 (link para o próprio).** `not arq.is_symlink()` antes do `resolve() == proprio`: o nome selado trocado por link para o brief conferido continua na contagem. `test_link_para_o_proprio_nao_sai_da_contagem` mata o mutante e exige "(volta 3 do item)".
- **Specs realinhadas.** O M2 de v048-volta-selada injeta os `.md` presentes no mapa de selos, que é a mesma guarda (só o selado conta). O M4 de v048-volta-selada passou a ser a mesma troca do M6 novo, e a duplicata se aceita porque cada spec guarda o seu pedido. O M6 de v048-volta-selada e o M19 apenas acompanharam o trecho.
- `conferir_volta` passou a chamar `voltas_da_branch` antes do teste da numeração, para ter o `sem_prova`. Os argumentos não mudaram, então o comportamento das outras recusas é o mesmo.

## Achados
- A3 (recomendado) bin/forge-check:5154 · `arq.read_bytes()` lê o arquivo inteiro (antes eram 4096 bytes): um nome selado trocado por link para um arquivo regular enorme é lido e hasheado inteiro. Mesmo gatilho (escrita em docs/briefs/); conferir `st_size` contra um teto e, acima dele, tratar como sem prova.

## Parecer
Aprovado. O A1 e o A2 da 1.ª rodada estão resolvidos, com teste do ramo de falha e mutantes M5 a M7 que morrem. O A3 é recomendado e vira cartão depois do merge.
