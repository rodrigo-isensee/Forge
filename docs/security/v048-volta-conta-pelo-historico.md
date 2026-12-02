---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-volta-conta-pelo-historico
commit: 5a77b7ada7b1448fae96f5e9c5673df49913a0e1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (contagem de voltas pelo Histórico; E14.1286, revalidação da volta 2 do PR 1127)

Delta lido (`forge-check parecer delta`, 6d9ccfa9..5a77b7ad, sem o que veio da develop): no domínio, só `bin/forge-check` (`voltas_da_branch`: a prova do sha antes do próprio e o teto de 1 MiB) e `bin/forge-testes` (o `test_historico_sem_remover_selo` nas listas de seleção, vindo do #1128). Testes e mutantes lidos como prova. A rodada anterior fica no git (f35ffda6).

## Gatilhos
Gatilhos: controle de processo protegido (`bin/forge-check`, contagem de voltas do `R-QA`).

## Detalhe dos achados
- **A4 (anterior) fechado.** O conteúdo é lido e o sha256 provado contra os selos do nome antes (`bin/forge-check:5159`); o próprio só sai da contagem depois, com o sha dele nos selos e sem ser link (5163). O brief à mão gravado sobre o nome de uma volta selada tem outro sha, cai em `sem_prova` e conta: a S6 reprova com `volta: Entregar (volta 3 do item) sem`. Teste: `test_a_mao_no_nome_de_volta_selada_conta`; mutantes M8 a M10 (`tests/mutantes/v048-volta-conta-pelo-historico-2.json`) mortos.
- **Teto de 1 MiB** (5155-5158): o tamanho vem do `fstat` do descritor já aberto e a leitura é limitada a `TETO + 1` bytes. O arquivo que cresce ou encolhe entre o `fstat` e a leitura dá um sha256 que não bate com o selo e conta como volta sem prova (falha fechada, nunca baixa a contagem). O selado legítimo acima do teto também conta: sobe a contagem, não a baixa. A troca por link entre a leitura e o `is_symlink` faz o próprio não sair (conta a mais). Testes: `test_selado_acima_do_teto_conta_sem_ser_lido` e `test_selado_no_teto_e_lido` (borda). A troca por fila nomeada entre o `is_file` e o `open` trava a conferência: já valia na base (`is_file` e depois a leitura), não é caminho novo.
- **A3**: tratado no #1128, já mesclado; fora deste parecer.
- **Sem regressão**: os 27 testes dos dois módulos de abuso passam e os mutantes M1 a M7 seguem mortos com o código novo. `bin/forge-testes` só acrescenta um módulo às listas de seleção, sem afrouxar nada.
- **Cartão (variante livre na base, por ordem do dono):** a prova do próprio relê o arquivo pelo caminho (5155-5163), não os bytes que a conferência leu (`conteudo` em `avaliar_brief`, 9982). Um laço em segundo plano trocando o nome selado entre o brief à mão e a cópia selada faz a conferência ler o à mão e a contagem ler o selado: na sonda avulsa (fora do repositório, sobre a `_Base` do teste), 6 de 20 conferências deram `volta: ok` e `resultado: aprovado` com o sha do brief à mão; o controle parado reprova. Na base, o mesmo brief passava sem corrida nenhuma (o próprio saía pelo caminho), então vira cartão, não achado. Severidade baixa: pede um processo de corrida deliberado, e a linha `arquivo:` da conferência grava o sha do brief à mão. Correção mínima: passar à `conferir_volta` o sha256 dos bytes conferidos e pular o próprio só quando esse sha está em `shas[nome]`, sem reler o arquivo. Esforço P. Dono: autor da branch.

## Parecer
- ci: 5a77b7ada7b1448fae96f5e9c5673df49913a0e1 verde
- Abuso: `python3 -m unittest tests.test_volta_conta_pelo_historico tests.test_brief_volta_selada` rodou 27 testes OK na cópia de revisão; `forge-mutante` nos dois specs matou M1 a M10.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei o `forge-check parecer delta`, os módulos de abuso, o `forge-mutante`, uma sonda de corrida avulsa e o `gh pr checks`/`gh run list`. O delta não traz credencial, dependência nem workflow.
