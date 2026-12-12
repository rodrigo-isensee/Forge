---
tipo: review
contrato: 1
pedido: v051
branch: melhoria/v051-arquivar-historico
commit: ade50ef8cebe9f01f2cf8035cb191e264a520b7d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v051-arquivar-historico

Etapa E2.7 (brief `v051-tech-lead-5`), PR 1405, revalidação no head ade50ef8 por instância que não é a autora, em cópia própria (`forge-copia clone --revisao`). A 1.ª rodada (dcb79ca8, no 837237bd) reprovou por A1 e A2; A3 era recomendado. A 2.ª, no eafbbf2c, deu A1 e A2 por resolvidos, aceitou o motivo de A3 e reprovou só pelo CI (A4); não chegou ao remoto e fica registrada aqui. Esta é a 3.ª, no ade50ef8.

## Delta lido
`forge-check parecer delta docs/reviews/v051-arquivar-historico.md`: intervalo 837237bd..ade50ef8, sem o que veio da develop; no domínio `bin/forge-check`, `changelog.d/v051-arquivar-historico.md`, `tests/mutantes/v051-2.json`, `tests/mutantes/v051-4.json` e `tests/test_arquivar_historico.py`. O trecho 837237bd..eafbbf2c foi lido na 2.ª rodada (abaixo); nesta, só eafbbf2c..ade50ef8: o merge dd80f4f5 da develop (traz o #1404; muda `bin/forge_erros.py`, vindo da develop, e não toca `bin/forge-check`) e o 70f941bf, que troca a soma de duas raízes por `fe.erros_dos_pedidos(self.raiz)[0]` em `tests/test_arquivar_historico.py:97`.

## CI
- ci: ade50ef8cebe9f01f2cf8035cb191e264a520b7d verde

`gh pr checks 1405` no ade50ef8 (run 48823511742): as dez partes da suíte, instalação, baterias (passos, pareceres, python 3.14, verificações longas), teto de pulados, árvore já provada e catraca (conferência) verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. A parte 5/10, vermelha no eafbbf2c, passou.

## Achados anteriores
- A1 (CI parte 3/10, SaidaSanitizada): resolvido. As três f-strings passam por `caminho_impresso` (`nome`, `id_`) e a mensagem de erro por `nome_seguro`; a parte 3/10 está verde no head.
- A2 (`E<n> entregue` de etapa listada saía): resolvido. A linha cujo termo `[\w.]+` é um id de `## Etapas` fica no pedido; é a mesma tokenização do índice `por_termo` do `etapas_do_proximo` e mais larga que o `ID_DE_ETAPA_ARQUIVADA` do `etapa_entregue_na_linha`, logo nenhuma linha que dá estado a etapa listada sai. Sondas S1 e S2 refeitas abaixo: estado igual.
- A3 (recomendado, regravar por temporário e troca): o motivo do autor procede. O `gravar_no_historico` (bin/forge-check:11733) abre o pedido, espera o `flock` e grava no descritor que já tem; se o arquivamento trocasse o inode por `rename`, quem esperava a trava gravaria a linha no inode antigo, já desligado, e ela sumiria sem erro. A regravação no mesmo inode, sob a mesma trava, é a escolha certa aqui; o risco de queda no meio fica reduzido pela ordem (arquivo com `fsync` antes). A3 sai sem cartão.
- A4 (2.ª rodada; tests/test_arquivar_historico.py:102 contava o erro das 09:10 em dobro com o E2.1 da develop): resolvido no 70f941bf; parte 5/10 verde no ade50ef8.

## Mutantes da 1.ª rodada (837237bd)
- M4 a M19 (`tests/mutantes/v051-2.json` e `v051-3.json`): o `forge-mutante --processos 1` recusou por carga (load1/nproc 1.00 no teto 0.75, nada executado). Apliquei cada um à mão, numa cópia da árvore sem `.git`, com a troca `de`→`para` (âncora única conferida) e os testes declarados: os 16 morreram.

## Conferido no delta (2.ª rodada, 837237bd..eafbbf2c)
- Linhas protegidas: `cobertas` passa a cobrir toda linha do trecho que o `LINHA_PROTEGIDA` casa no texto inteiro (inclusive o trecho de várias linhas, data vazia seguida de `DECISÃO DO DONO`), e não só a linha que casa no início. Na cópia do `v049.md` (1196552 bytes), `--ate '2026-12-10 23:59'` moveu 1699 linhas: as 2427 protegidas seguem no pedido (multiconjunto igual, zero no arquivo) e nenhuma linha sumiu (pedido + arquivo contém o original).
- Ordem e falha: o arquivo recebe `write`, `flush` e `fsync` antes de o pedido ser regravado; `OSError` nesse trecho devolve rc 2 com o pedido byte a byte igual (teste `test_falha_ao_gravar_o_arquivo_deixa_o_pedido_igual`).
- TETO: `bin/forge_erros.py` fora do diff da branch; `TETO, TETO_DO_HISTORICO = 1_000_000, 8_000_000` (linha 20) intacto.
- Tamanho (H1): o delta soma 24 linhas de código ao item; o item segue dentro de 150, um comportamento.
- Mutantes M7 (reancorado) e M20 a M23: o `forge-mutante --processos 1 --ids M7,M20,M21,M22,M23` recusou por carga (load1/nproc 1.00 no teto 0.75, nada executado). Apliquei cada um à mão numa cópia da árvore sem `.git` (âncora `de` única conferida, troca `de`→`para`, só os testes declarados): sem mutação, os cinco conjuntos passam; com ela, os cinco morrem (M7, M20 e M21 com 2 falhas, M22 com 1 erro, M23 com 1 falha).
- Testes do item na branch: `python3 -m unittest tests.test_arquivar_historico`, 16 testes, OK.

## Conferido no delta (3.ª rodada, eafbbf2c..ade50ef8)
- A4: o teste compara as chaves de `erros_dos_pedidos(self.raiz)` antes e depois de arquivar; com o E2.1 na árvore, a raiz já lê `docs/pedidos/arquivo/` com a chave do pedido de origem. O teste segue com dente: sem essa leitura, o erro das 09:10 sai da contagem e as listas diferem. `shutil` segue em uso (linha 40).
- No ade50ef8 local: `python3 -m unittest tests.test_arquivar_historico`, 16 testes, OK.
- TETO: `TETO, TETO_DO_HISTORICO = 1_000_000, 8_000_000` (`bin/forge_erros.py:20`) igual depois do merge.

## Sondas
- S1 · pedido com E1.1 e E1.2 listadas e `- 2026-01-01 09:00: E1.1 entregue (dev-x): feito.`; proximo, arquivar-historico --ate '2026-01-02 00:00', proximo · espera: E1.1 fora da lista e passo E1.2 nas duas · obtido: igual nas duas; a linha ficou no pedido
- S2 · cópia do docs/pedidos/v049.md em raiz própria; proximo v049, arquivar-historico v049 --ate '2026-12-10 23:59', proximo v049 · espera: saída do proximo idêntica · obtido: idêntica (98 entregues ou com PR mesclado nas duas; diff vazio)
- S3 · cópia do head eafbbf2c com bin/forge_erros.py de origin/develop; python3 -m unittest tests.test_arquivar_historico · espera: 16 OK · obtido: 1 falha em test_erros_lidos_sao_os_mesmos_com_a_chave_do_pedido, a mesma do CI

## Parecer
Aprovado. A1, A2 e A4 resolvidos e provados (S1, S2, CI do ade50ef8 verde), o motivo de não adotar A3 procede, os mutantes M7 e M20 a M23 morrem (aplicados à mão; o `forge-mutante` recusou por carga) e as condições da decisão do dono seguem: nenhuma linha protegida sai do pedido, o arquivo é gravado com `fsync` antes de o pedido perder linhas e o TETO de 1000000 bytes não subiu.
