---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-historico-brief-removido
commit: 5613cd8197e1f4f7650e3dc93ee2c9a160ca884c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1171, I-213, E1.149, volta 1)

Revalidação por delta (`forge-check parecer delta`, intervalo `a0806ed2..5613cd81`): no domínio só `hooks/conformidade.py` (`acrescenta_linha_de_portao`, `:1700`, e `remove_linha_protegida`, `:1754`); o teste e a spec de mutantes foram lidos como prova do achado. A rodada anterior fica no git.

ci: `gh pr checks 1171` no head 5613cd81: suíte 3.12 partes 1 a 10, baterias (pareceres, passos, verificações longas, python 3.14, suíte verde falta parecer), instalação 3.14, teto de pulados, árvore já provada, catraca (conferência) e catraca (conferência verde, falta rótulo) em pass; o único `fail` é a catraca do run 47273774652, que se declara superada ("há 1 rodada(s) mais nova(s) da catraca neste head; esta não decide"), e a rodada mais nova (run 47273836338) passou.

## Gatilhos
Gatilhos: hook de controle (R-CONFORMIDADE), guarda do Histórico do pedido (HISTORICO-SEM-REMOVER-SELO), guarda irmã do acréscimo de linha de portão (M1)

## Estado dos achados anteriores
- **A1 (bloqueante): resolvido.** As duas guardas trocaram o `os.path.normpath` léxico por `realpath_pela_pasta(os.path.join(str(pasta), os.path.expanduser(caminho)))` (`hooks/conformidade.py:1700` e `:1754`), a mesma resolução do `checar_escrita` (`:1258`): o regex `docs/pedidos/[^/]+\.md$` passa a ver o destino real, com link de arquivo, link de pasta (`pedidos` ou `docs`, a grafia S3 da rodada anterior) e `..` resolvidos. O relativo continua preso à pasta do hook (o `join` com `pasta`). As sondas S1, S2, S4, S14 e S15 estão no teste `test_link_e_caminho_relativo_nao_tiram_nem_acrescentam_a_linha` (`tests/test_historico_sem_remover_selo.py:157`) e recusam (rc=2, motivo da guarda), com o acréscimo pelo link e pela pasta link também recusado e o link para fora do pedido livre (`livre-fora`, rc=0). Rodado aqui: 5 testes, OK. Mutantes da spec (`forge-mutante tests/mutantes/v049-historico-brief-removido.json`, carga 4,27 < 8): HN-M1 a HN-M6 morreram, incluindo a volta ao `normpath` nas duas guardas (HN-M3, HN-M5) e a perda do `join` com a pasta (HN-M4, HN-M6).
- **S9 e S10** (o `ln -s` livre no Bash do projeto): fora deste PR, cartão à parte de outra guarda, como na rodada anterior; com o realpath nas duas guardas, o link criado deixa de abrir caminho para tirar ou acrescentar a linha.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varreduras de segredo e de workflow não se aplicam (o delta só toca o hook, o teste, a spec e o fragmento do changelog).
