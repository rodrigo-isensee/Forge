---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-i231-volta-bytes-conferidos
commit: f619e4347915a29fbd6fa558185b507471b8288d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049, I-231 (PR 1192, etapa E1.270)

Revisão estática do diff `543de6cf..f619e434` (`bin/forge-check`, testes e specs de mutante), com os ataques AT1 a AT3 de `docs/security/ameacas/v049-i231-ataques.md` (E1.259) e duas sondas locais de mutação pontual em repositório sintético. Regras: `R-SEGURANCA`, `R-QA`, `R-PROVA`. CI do head f619e434: todos os checks de conteúdo verdes (suíte 10/10, bateria, instalação, catraca); pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono.

## Gatilhos
Gatilhos: controles-do-forge (`bin/forge-check`, contagem de voltas do brief selado, `R-QA`).

## Resultado por ataque
- **Resíduo (1), o sha vem do chamador:** `conferir_volta` não recalcula mais o sha do `texto`; `avaliar_brief` passa o sha256 do `conteudo` lido (`bin/forge-check:10288`). Sem `sha_conferido`, o próprio não sai (falha fechada; o chamador de `brief gerar --volta`, `:5441`, não passa `proprio` e conta tudo).
- **Resíduo (2), sem segunda consulta ao caminho:** `Path(brief).resolve()` saiu; o próprio é a identidade `(st_dev, st_ino)` do mesmo descritor dos bytes lidos (`ler_com_identidade`, `:5353`; chamadores `:10477`, `:10627`, `:11469`) e, depois da regravação do `selar`, a do temporário que o `os.replace` leva ao nome (`:11452`, `:11491`), com `conteudo` igual aos bytes gravados. Na contagem, a identidade do selado relido sai do mesmo `fstat` da releitura (`:5385`), e o sha dos bytes conferidos segue exigido nos selos do nome (`:5386`).
- **AT1 cai:** `test_troca_entre_conferencia_e_contagem_reprova` (`tests/test_volta_conta_pelo_historico.py:291`), de ponta a ponta pelo `brief selar`, com a troca no mesmo inode (escrita no lugar): a identidade bate, o sha do à mão não está nos selos, reprova com `(volta 3 do item) sem` e não sela.
- **AT2 cai (brief trocado em laço não aprova):** `test_troca_em_laco_nunca_aprova_o_a_mao` (`:300`), `os.replace` em thread, até 40 conferências e 10 s, exige ao menos uma rodada que leu o à mão e zero aprovações.
- **AT3 cai:** `test_link_para_o_selado_nao_tira_o_proprio` (`:325`): link fixo fora de `docs/briefs/`, troca por link e cópia de outra pasta; o selado apontado conta e o link dentro de `docs/briefs/` segue fora (A1/S4 do #1127, `:77`, intacto).
- **Nada novo lê o disco fora dos bytes conferidos:** as leituras novas são o mesmo descritor (`fstat` + `read`) e o `fstat` do temporário recém-escrito; a releitura dos selados na contagem é a de antes, provada byte a byte contra os selos. O `is_symlink()` de `:5385` é anterior e só pode tirar o próprio quando os bytes conferidos já são um selado do nome (não explorável: a troca por ali só faz contar a mais).

Sondas locais (mutação pontual, revertida em seguida; nenhum bloqueante, por isso fora do bloco `## Sondas`): sem o teste do sha (`:5386` como `if True`), AT1 e AT2 falham; sem o teste da identidade (`:5385` sem `identidade == proprio`), AT3 falha. Rodados localmente: `AtaquesDaContagem`, `ProprioPelosBytesConferidos` e `VoltaSelada.test_volta_selada_reconferida_nao_e_sucessora_de_si`, 6 testes OK. A suíte inteira vale pelo CI do head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas de varredura (segredos, SAST, workflows) ausentes do PATH desta estação; o diff não toca workflow, dependência nem segredo, então a lacuna não muda o parecer.
